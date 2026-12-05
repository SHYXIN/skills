import { createUserMessage } from '@deepseek-ai/dsh-llm';
import { isUserInvocable, renderSkillContent } from '@deepseek-ai/dsh-skill';
import { HIDDEN_COMMAND_NAMES, isLocalCommandName, parseCommandName, LOCAL_COMMANDS } from '../../commands.js';
import { t } from '../../i18n.js';
import { serviceForAgent } from '../presets.js';
import { hasCommandErrorCode, mapCommandError } from '../command-errors.js';
import { outsideActivation } from '../host-access.js';
const SKILL_COMMAND_RETRY_MS = 800;
const MAX_SKILL_RETRY_ATTEMPTS = 3;
/** Owns the merged catalog, host registrations, retry timer and all skill reads. */
export function createSkillCatalog(ctx, deps) {
    let commandListSeq = 0;
    let skillCommandSeq = 0;
    let lastGoodSkills;
    const registrations = new Map();
    const refused = new Set();
    let retry;
    let retryAttempts = 0;
    let released = false;
    const resetRetry = () => {
        if (retry !== undefined)
            clearTimeout(retry);
        retry = undefined;
        retryAttempts = 0;
    };
    const viewOptions = (agent) => ({ scope: agent, cwd: deps.cwd() });
    const registryFor = (agent) => serviceForAgent(ctx, agent, 'skills');
    const refreshCommands = () => {
        if (!deps.owner.current())
            return;
        const target = deps.agent();
        const token = ++commandListSeq;
        const merged = [...LOCAL_COMMANDS];
        if (deps.commandService !== undefined) {
            for (const descriptor of deps.commandService.list(target)) {
                if (!deps.owner.current())
                    return;
                if (HIDDEN_COMMAND_NAMES.has(descriptor.name) || merged.some(command => command.name === descriptor.name))
                    continue;
                const descriptions = deps.commandDescriptions(descriptor.name);
                // `images` became `attachments` upstream (composer attachment
                // admission); read both so older cohorts keep their image commands.
                const input = descriptor.input;
                // A skill's registration hint exists only because the descriptor shape
                // requires one; the palette row is the skill's own description, so
                // never render it as a tag.
                const skill = registrations.has(descriptor.name);
                merged.push({ name: descriptor.name, description: descriptor.description, ...(descriptions === undefined ? {} : { descriptions }), ...(skill || input?.hint === undefined ? {} : { tag: input.hint }), external: true, acceptsImages: input?.attachments ?? input?.images === true, ...(skill ? { skill: true } : {}) });
            }
        }
        if (!deps.owner.current() || target !== deps.agent())
            return;
        deps.setCommands(merged);
        if (!deps.owner.current() || target !== deps.agent())
            return;
        const registry = registryFor(target);
        if (registry === undefined)
            return;
        const restore = () => {
            if (!deps.owner.current() || target !== deps.agent())
                return;
            const fallback = lastGoodSkills?.agent === target ? lastGoodSkills.commands : [];
            const entries = fallback.filter(entry => !merged.some(command => command.name === entry.name));
            if (entries.length > 0)
                deps.setCommands([...merged, ...entries]);
        };
        void registry.snapshot(viewOptions(target)).then(observation => {
            if (!deps.owner.current() || token !== commandListSeq || target !== deps.agent())
                return;
            if (!observation.complete) {
                ctx.logger.warn('skill command merge: incomplete catalog observation, keeping last-good skills');
                restore();
                return;
            }
            // Cache the observation, not the delta: registered skills are already
            // in merged on later reads. Local/host collisions still win on restore.
            const skills = [];
            for (const skill of observation.skills) {
                if (isUserInvocable(skill) && !skills.some(command => command.name === skill.name)) {
                    skills.push({ name: skill.name, description: skill.description, skill: true });
                }
            }
            lastGoodSkills = { agent: target, commands: skills };
            const added = skills.filter(entry => !merged.some(command => command.name === entry.name));
            if (added.length > 0 && deps.owner.current() && target === deps.agent())
                deps.setCommands([...merged, ...added]);
        }).catch((error) => {
            if (!deps.owner.current() || token !== commandListSeq || target !== deps.agent())
                return;
            ctx.logger.warn('skill command merge failed: %o', error);
            restore();
        });
    };
    const refreshSkillCommands = async (fromRetry = false) => {
        if (released || !deps.owner.current() || deps.commandService === undefined)
            return;
        const commands = deps.commandService;
        // Explicit refreshes (including skills/change and agent swaps) supersede
        // the old ladder. Only the timer continuation consumes the same budget.
        if (!fromRetry)
            resetRetry();
        const token = ++skillCommandSeq;
        const target = deps.agent();
        const registry = registryFor(target);
        if (registry === undefined)
            return;
        let observation;
        try {
            observation = await registry.snapshot(viewOptions(target));
        }
        catch (error) {
            if (deps.owner.current() && token === skillCommandSeq && target === deps.agent())
                ctx.logger.warn('skill commands: catalog read failed: %o', error);
            return;
        }
        if (!deps.owner.current() || token !== skillCommandSeq || target !== deps.agent())
            return;
        if (!observation.complete) {
            if (retry === undefined && retryAttempts < MAX_SKILL_RETRY_ATTEMPTS) {
                const delay = SKILL_COMMAND_RETRY_MS * 2 ** retryAttempts++;
                retry = setTimeout(() => {
                    retry = undefined;
                    if (token === skillCommandSeq && target === deps.agent())
                        void refreshSkillCommands(true);
                }, delay);
                retry.unref?.();
            }
            // Partial reads cannot revoke callable handlers or replace descriptions.
            // Keep the last-good registrations until an authoritative observation.
            return;
        }
        resetRetry();
        const wanted = new Map(observation.skills
            .filter(isUserInvocable)
            .filter(skill => parseCommandName(`/${skill.name}`)?.name === skill.name)
            .filter(skill => !isLocalCommandName(skill.name))
            .map(skill => [skill.name, skill.description]));
        for (const [name, entry] of registrations) {
            if (wanted.get(name) === entry.description)
                continue;
            entry.dispose();
            registrations.delete(name);
        }
        for (const [name, description] of wanted) {
            if (registrations.has(name) || refused.has(name) || commands.find(target, name) !== undefined)
                continue;
            try {
                // The channel owns this registration; a row only triggers the refresh.
                // Keep its root effect outside that row's activation, while retaining
                // the disposer in the channel's existing lifetime ledger.
                const dispose = outsideActivation(() => commands.register({
                    name, description, recordInput: false,
                    // A skill gesture is a model route, so composer images belong to it:
                    // declaring `attachments` is what makes the composer admit a pasted
                    // image instead of refusing the gesture, and what makes the registry
                    // hand the admitted durable blocks to the handler below. The hint is
                    // required by the descriptor shape and is suppressed from the
                    // palette (the skill's own description is the row text).
                    input: { hint: t('skill-command-input-hint'), attachments: true },
                    handler: async ({ agent: invoker, rawInput, attachments = [], signal }) => {
                        // Composer images ride the gesture into the same user message.
                        // They arrive admitted (durable references); the channel rebinds
                        // them to the line's `[Image #N]` placeholders, so nothing is
                        // stored twice and no image is dropped on the way to the model.
                        // A runtime that predates attachment admission (or a direct
                        // caller) passes none: default to an empty batch rather than
                        // turning every skill gesture into a TypeError.
                        const images = attachments.flatMap(entry => entry.type === 'image' ? [entry.attachment] : []);
                        // This registration is bound to this Channel; retained handlers
                        // must never redirect another agent into its current session.
                        if (!deps.owner.current() || invoker !== deps.agent())
                            return { kind: 'error', text: t('skill-unavailable', { name }) };
                        const tools = ctx.get('tools');
                        if (tools?.get('skill', invoker) !== undefined) {
                            if (!deps.owner.current() || invoker !== deps.agent())
                                return { kind: 'error', text: t('skill-unavailable', { name }) };
                            deps.deliverUserText(`/${name}${rawInput}`, deps.working() ? 'steer' : 'followup', undefined, images);
                            return { kind: 'success' };
                        }
                        const skill = await registryFor(invoker)?.get(name, { ...viewOptions(invoker), signal });
                        if (skill === undefined || !isUserInvocable(skill))
                            return { kind: 'error', text: t('skill-unavailable', { name }) };
                        if (!deps.owner.current() || invoker !== deps.agent())
                            return { kind: 'error', text: t('skill-unavailable', { name }) };
                        // No `skill` tool: deliver the gesture as the user's own line and
                        // attach the rendered body. The channel's resident pre-step
                        // listener appends the body AFTER the admitted batch — the same
                        // shape/order as dsh-tool-skill's gesture boundary (#842).
                        const bodyMessage = createUserMessage({ content: [{ type: 'text', text: renderSkillContent(skill) }], source: { kind: 'skill-invocation', name, form: 'instructions' } });
                        deps.deliverUserText(`/${name}${rawInput}`, deps.working() ? 'steer' : 'followup', bodyMessage, images);
                        return { kind: 'success' };
                    },
                }));
                registrations.set(name, { dispose, description });
                ctx.get('tuiEffectLedger')?.record({ operation: 'create', resource: { kind: 'command', id: name }, result: 'applied' }, ctx);
            }
            catch (error) {
                const mapped = mapCommandError(error);
                refused.add(name);
                ctx.logger.warn(`skill commands: "${name}" not registrable%s: %o`, hasCommandErrorCode(mapped, 'DUPLICATE_CONTRIBUTION_ID') ? ' (DUPLICATE_CONTRIBUTION_ID)' : '', mapped);
                ctx.get('tuiEffectLedger')?.record({ operation: 'create', resource: { kind: 'command', id: name }, result: 'failed', errorCode: hasCommandErrorCode(mapped, 'DUPLICATE_CONTRIBUTION_ID') ? 'DUPLICATE_CONTRIBUTION_ID' : 'COMMAND_FAILED' }, ctx);
            }
        }
    };
    const release = () => {
        if (released)
            return;
        released = true;
        skillCommandSeq += 1;
        resetRetry();
        for (const entry of registrations.values())
            entry.dispose();
        registrations.clear();
    };
    const start = () => {
        if (!deps.owner.current())
            return;
        // Establish a single idempotent teardown before the first registration;
        // a later ctx.on() throw then rolls back every earlier listener.
        const owned = [deps.owner.own(release)];
        try {
            owned.push(deps.owner.own(ctx.on('commands/change', refreshCommands)));
            owned.push(deps.owner.own(ctx.on('skills/change', () => { refreshCommands(); void refreshSkillCommands(); })));
            if (!deps.owner.current()) {
                for (const dispose of owned.reverse())
                    dispose();
                return;
            }
            refreshCommands();
            void refreshSkillCommands();
        }
        catch (error) {
            for (const dispose of owned.reverse())
                dispose();
            throw error;
        }
    };
    return { start, release, refreshCommands, refreshSkillCommands, registryFor, viewOptions };
}
