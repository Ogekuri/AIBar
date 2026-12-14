/**
 * @file
 * @brief Exercise AGY reset labels on reused GNOME quota bars.
 * @details Render CLI records with a fixed clock and isolated Shell actors.
 * @satisfies REQ-168, REQ-278, TST-064
 */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const file = path.resolve(__dirname,
    '../../src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js');
const source = fs.readFileSync(file, 'utf8')
    .replace(/^import .*$/gm, '')
    .replace('export default class', 'class');
const indicator = vm.runInNewContext(source + '\nnew AIBarIndicator()', {
    GLib: {get_home_dir: () => '', idle_add() {}},
    GObject: {registerClass: cls => cls},
    PanelMenu: {Button: class {}},
    Extension: class {},
    Date: class extends Date {
        static now() { return Date.parse('2026-12-14T12:00:00Z'); }
    },
});

/** @brief Create an in-memory label supporting Shell visibility changes. */
function actor() {
    return {
        set_text(value) { this.text = value; },
        show() { this.visible = true; },
        hide() { this.visible = false; },
        set_width() {},
    };
}
const quotas = JSON.parse(fs.readFileSync(0, 'utf8'));
const sourceSnapshot = JSON.stringify(quotas);
const bars = quotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
const card = {agyQuotaBars: bars};
for (const key of ['updateAtLabel', 'errorLabel', 'progressContainer', 'progressBg',
    'progressFill', 'windowBars', 'resetsLabel', 'costLabel', 'byokLabel', 'requestsLabel', 'tokensLabel'])
    card[key] = actor();

indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: quotas}});
const malformedFiveHourPeer = quotas.find(quota =>
    quota.quota_key === 'claude_gpt_five_hour' &&
    quota.reset_at_source_nonempty === true &&
    !Number.isFinite(quota.reset_at_epoch_ms));
const expectedInitialResets = malformedFiveHourPeer
    ? ['Resets in: 1h 2m', '', 'Resets in: 1d 0h 0m', 'Resets in: 1d 0h 0m', '']
    : ['Resets in: 1h 2m', 'Resets in: 1h 2m',
        'Resets in: 1d 0h 0m', 'Resets in: 1d 0h 0m', ''];
assert.deepEqual(bars.map(bar => bar.resetLabel.text), expectedInitialResets);
assert.deepEqual(bars.map(bar => bar.resetLabel.visible),
    expectedInitialResets.map(text => text !== ''));
assert.equal(JSON.stringify(quotas), sourceSnapshot);

const sharedQuotas = quotas.map(quota => ({...quota}));
for (const quota of sharedQuotas) {
    if (quota.quota_key === 'claude_gpt_five_hour') {
        quota.reset_at_epoch_ms = Date.parse('2026-12-14T13:02:00Z');
        quota.reset_at_source_nonempty = true;
    }
    if (quota.quota_key === 'claude_gpt_weekly') {
        quota.reset_at_epoch_ms = Date.parse('2026-12-15T12:00:00Z');
        quota.reset_at_source_nonempty = true;
    }
}
const independentQuotas = quotas.map(quota => ({...quota}));
for (const quota of independentQuotas) {
    if (quota.quota_key === 'claude_gpt_five_hour') {
        quota.reset_at_epoch_ms = Date.parse('2026-12-14T14:00:00Z');
        quota.reset_at_source_nonempty = true;
    }
    if (quota.quota_key === 'claude_gpt_weekly') {
        quota.reset_at_epoch_ms = Date.parse('2026-12-16T12:00:00Z');
        quota.reset_at_source_nonempty = true;
    }
}
const independentBars = independentQuotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
card.agyQuotaBars = independentBars;
indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: independentQuotas}});
assert.deepEqual(independentBars.map(bar => bar.resetLabel.text), [
    'Resets in: 1h 2m', 'Resets in: 2h 0m',
    'Resets in: 1d 0h 0m', 'Resets in: 2d 0h 0m', '',
]);

const reverseQuotas = quotas.map(quota => ({...quota}));
for (const quota of reverseQuotas) {
    if (quota.quota_key === 'gemini_five_hour') {
        delete quota.reset_at_epoch_ms;
        quota.reset_at_source_nonempty = false;
    }
    if (quota.quota_key === 'claude_gpt_five_hour') {
        quota.reset_at_epoch_ms = Date.parse('2026-12-14T14:00:00Z');
        quota.reset_at_source_nonempty = true;
    }
    if (quota.quota_key === 'gemini_weekly') {
        quota.reset_at_epoch_ms = '';
        quota.reset_at_source_nonempty = false;
    }
    if (quota.quota_key === 'claude_gpt_weekly') {
        quota.reset_at_epoch_ms = Date.parse('2026-12-16T12:00:00Z');
        quota.reset_at_source_nonempty = true;
    }
}
const reverseBars = reverseQuotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
const reverseSnapshot = JSON.stringify(reverseQuotas);
card.agyQuotaBars = reverseBars;
indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: reverseQuotas}});
assert.deepEqual(reverseBars.map(bar => bar.resetLabel.text), [
    'Resets in: 2h 0m', 'Resets in: 2h 0m',
    'Resets in: 2d 0h 0m', 'Resets in: 2d 0h 0m', '',
]);
assert.equal(JSON.stringify(reverseQuotas), reverseSnapshot);

const invalidQuotas = quotas.map(quota => ({...quota}));
for (const quota of invalidQuotas) {
    if (quota.quota_key === 'claude_gpt_five_hour') {
        quota.reset_at_epoch_ms = 'invalid';
        quota.reset_at_source_nonempty = true;
    }
    if (quota.quota_key === 'gemini_weekly') {
        quota.reset_at_epoch_ms = Date.parse('2026-12-13T23:59:59Z');
        quota.reset_at_source_nonempty = true;
    }
    if (quota.quota_key === 'claude_gpt_weekly') {
        delete quota.reset_at_epoch_ms;
        quota.reset_at_source_nonempty = false;
    }
}
const invalidBars = invalidQuotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
card.agyQuotaBars = invalidBars;
indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: invalidQuotas}});
assert.deepEqual(invalidBars.map(bar => bar.resetLabel.text),
    ['Resets in: 1h 2m', '', '', '', '']);

const bothMissingQuotas = quotas.map(quota => {
    const copy = {...quota};
    delete copy.reset_at_epoch_ms;
    copy.reset_at_source_nonempty = false;
    return copy;
});
const bothMissingBars = bothMissingQuotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
card.agyQuotaBars = bothMissingBars;
indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: bothMissingQuotas}});
assert.ok(bothMissingBars.every(bar => !bar.resetLabel.visible && bar.resetLabel.text === ''));

const partialQuotas = quotas
    .filter(quota => quota.quota_key === 'gemini_weekly')
    .map(quota => {
        const copy = {...quota};
        delete copy.reset_at_epoch_ms;
        copy.reset_at_source_nonempty = false;
        return copy;
    });
const partialBars = partialQuotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
card.agyQuotaBars = partialBars;
indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: partialQuotas}});
assert.equal(partialBars.length, 1);
assert.ok(partialBars.every(bar => bar.container.visible &&
    !bar.resetLabel.visible && bar.resetLabel.text === ''));

const legacyQuotas = quotas
    .filter(quota => quota.quota_key === 'gemini_five_hour' ||
        quota.quota_key === 'claude_gpt_five_hour')
    .map(quota => ({...quota}));
const legacyPeer = legacyQuotas.find(quota =>
    quota.quota_key === 'claude_gpt_five_hour');
delete legacyPeer.reset_at_epoch_ms;
delete legacyPeer.reset_at_source_nonempty;
const legacyBars = legacyQuotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
card.agyQuotaBars = legacyBars;
indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: legacyQuotas}});
assert.deepEqual(legacyBars.map(bar => bar.resetLabel.text), ['Resets in: 1h 2m', '']);

const sharedBars = sharedQuotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
card.agyQuotaBars = sharedBars;
indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: sharedQuotas}});
assert.deepEqual(sharedBars.map(bar => bar.resetLabel.text),
    ['Resets in: 1h 2m', 'Resets in: 1h 2m',
        'Resets in: 1d 0h 0m', 'Resets in: 1d 0h 0m', '']);
assert.deepEqual(sharedBars.map(bar => bar.resetLabel.visible), [true, true, true, true, false]);
