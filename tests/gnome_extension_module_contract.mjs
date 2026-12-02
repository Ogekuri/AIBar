/**
 * @file gnome_extension_module_contract.mjs
 * @brief ES-module import contract smoke test for the AIBar GNOME Shell extension.
 * @details Serves two purposes:
 * 1. Executable contract check: `node tests/gnome_extension_module_contract.mjs`
 *    exits non-zero when the extension source declares a static import whose
 *    specifier is outside the sanctioned `gi://` and `resource://` schemes
 *    enforced by the GNOME Shell 50 module loader (REQ-183).
 * 2. Static-check discovery anchor: the repository static check invokes
 *    `eslint --ignore-pattern tests/fixtures/** src tests`; this file is the
 *    first-party lintable ES module that makes the `tests` directory argument
 *    resolvable under ESLint v10 flat-config discovery.
 * @satisfies REQ-183
 */
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const EXTENSION_RELATIVE_PATH =
  "../src/aibar/aibar/gnome-extension/aibar@aibar.panel/extension.js";
const SANCTIONED_IMPORT_SCHEMES = ["gi://", "resource://"];
const STATIC_IMPORT_PATTERN = /^import\s+(?:[^'"]+\s+from\s+)?["']([^"']+)["'];?\s*$/gm;

const extensionPath = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  EXTENSION_RELATIVE_PATH,
);
const source = readFileSync(extensionPath, "utf8");
const importSpecifiers = [...source.matchAll(STATIC_IMPORT_PATTERN)].map(
  (match) => match[1],
);
const unsupportedSpecifiers = importSpecifiers.filter(
  (specifier) =>
    !SANCTIONED_IMPORT_SCHEMES.some((scheme) => specifier.startsWith(scheme)),
);

if (unsupportedSpecifiers.length > 0) {
  console.error(
    "Unsupported static import specifiers in extension.js:",
    unsupportedSpecifiers,
  );
  process.exit(1);
}
console.log("extension module import contract OK");
