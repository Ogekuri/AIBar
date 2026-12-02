/**
 * @file eslint.config.mjs
 * @brief ESLint flat configuration for the AIBar repository.
 * @details ESLint v9+ resolves only flat-config entry points (`eslint.config.*`);
 * this file is the canonical configuration consumed by the repository static
 * check (`eslint src tests` with `tests/fixtures` ignored through the CLI
 * flag). The only first-party JavaScript source is the GNOME Shell extension
 * (`src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js`), which
 * executes inside the GJS runtime of GNOME Shell 50.
 *
 * Rule policy:
 * - `sourceType: "module"` + modern ECMAScript parsing: the extension uses ES
 *   module imports (`gi://`, `resource://` schemes).
 * - `no-undef` is disabled: GJS platform objects (introspected libraries and
 *   Shell resources) are provided by the host runtime at import time and are
 *   not statically declared in a browser/node environment preset.
 * - Enabled rules cover deterministic correctness defects only (syntax-level
 *   hazards that must never ship); stylistic rules stay delegated to the
 *   `node --check` syntax gate executed by the same static check.
 * @satisfies PRJ-020 (pre-release pipeline must not fail on tooling gaps)
 */
export default [
  {
    files: ["src/**/*.js", "src/**/*.mjs", "tests/**/*.js", "tests/**/*.mjs"],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: "module",
    },
    rules: {
      "no-const-assign": "error",
      "no-debugger": "error",
      "no-dupe-args": "error",
      "no-dupe-else-if": "error",
      "no-dupe-keys": "error",
      "no-duplicate-case": "error",
      "no-fallthrough": "error",
      "no-import-assign": "error",
      "no-self-compare": "error",
      "no-shadow-restricted-names": "error",
      "no-unreachable": "error",
      "no-unsafe-negation": "error",
      "no-undef": "off",
      "valid-typeof": "error",
    },
  },
];
