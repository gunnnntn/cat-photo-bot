// Entrypoint for the Cutest Cat Photo Contest entry.
// Copies the committed entry.png (rendered by draw.py) to /output/entry.png.
import { chmodSync, copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Resolve the bot directory: MAKEFUN_BOT_DIR wins (the grader sets it when
// the program runs from another working directory), then this file's own
// directory, then the current working directory as a last resort.
const candidates = [
  process.env.MAKEFUN_BOT_DIR,
  dirname(fileURLToPath(import.meta.url)),
  process.cwd(),
].filter((p): p is string => typeof p === "string" && p.length > 0);

let src = "";
for (const dir of candidates) {
  const p = join(dir, "entry.png");
  if (existsSync(p)) {
    src = p;
    break;
  }
}
const outDir = process.env.OUTPUT_DIR ?? "/output";
const dest = join(outDir, "entry.png");

if (!src) {
  console.error("entry.png not found in any candidate directory");
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dest);
chmodSync(dest, 0o644);
console.log(`wrote ${dest} from ${src}`);
