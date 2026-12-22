import fs from "node:fs";
import { build } from "esbuild";
const bundle = await build({
  entryPoints: ["src/main.js"],
  bundle: true,
  format: "iife",
  minify: true,
  write: false,
  loader: { ".woff2": "dataurl", ".mp3": "dataurl" },
});
let html = fs
  .readFileSync("src/index.html", "utf8")
  .replace("/*ENGINE*/", () =>
    bundle.outputFiles[0].text.replaceAll("</script", "<\\/script"),
  );
fs.writeFileSync("Krishna_360.html", html);
