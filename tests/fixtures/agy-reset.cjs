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
const bars = quotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
const card = {agyQuotaBars: bars};
for (const key of ['updateAtLabel', 'errorLabel', 'progressContainer', 'progressBg',
    'progressFill', 'windowBars', 'resetsLabel', 'costLabel', 'byokLabel', 'requestsLabel', 'tokensLabel'])
    card[key] = actor();

indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: quotas}});
assert.deepEqual(bars.map(bar => bar.resetLabel.text),
    ['Resets in: 1h 2m', '', 'Resets in: 1d 0h 0m', '', '']);
assert.deepEqual(bars.map(bar => bar.resetLabel.visible), [true, false, true, false, false]);

const sharedQuotas = quotas.map(quota => ({...quota}));
for (const quota of sharedQuotas) {
    if (quota.quota_key === 'claude_gpt_five_hour')
        quota.reset_at_epoch_ms = Date.parse('2026-12-14T13:02:00Z');
    if (quota.quota_key === 'claude_gpt_weekly')
        quota.reset_at_epoch_ms = Date.parse('2026-12-15T12:00:00Z');
}
const independentQuotas = quotas.map(quota => ({...quota}));
for (const quota of independentQuotas) {
    if (quota.quota_key === 'claude_gpt_five_hour')
        quota.reset_at_epoch_ms = Date.parse('2026-12-14T14:00:00Z');
    if (quota.quota_key === 'claude_gpt_weekly')
        quota.reset_at_epoch_ms = Date.parse('2026-12-16T12:00:00Z');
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

card.agyQuotaBars = bars;

delete quotas[0].reset_at_epoch_ms;
quotas[1].reset_at_epoch_ms = 'invalid';
quotas[2].reset_at_epoch_ms = 'invalid';
indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: quotas}});
assert.ok(bars.every(bar => bar.container.visible && !bar.resetLabel.visible && bar.resetLabel.text === ''));

const sharedBars = sharedQuotas.map(() => ({
    container: actor(), label: actor(), pctLabel: actor(), barFill: actor(), resetLabel: actor(),
}));
card.agyQuotaBars = sharedBars;
indicator._populateProviderCard(card, 'agy', {raw: {agy_quotas: sharedQuotas}});
assert.deepEqual(sharedBars.map(bar => bar.resetLabel.text),
    ['Resets in: 1h 2m', 'Resets in: 1h 2m',
        'Resets in: 1d 0h 0m', 'Resets in: 1d 0h 0m', '']);
assert.deepEqual(sharedBars.map(bar => bar.resetLabel.visible), [true, true, true, true, false]);
