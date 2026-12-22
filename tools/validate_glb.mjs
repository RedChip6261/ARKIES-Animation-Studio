import fs from "node:fs";
import validator from "gltf-validator";
const file = process.argv[2] || "samples/Krishna_F001.glb";
const report = await validator.validateBytes(
  new Uint8Array(fs.readFileSync(file)),
);
console.log(JSON.stringify(report.issues, null, 2));
if (report.issues.numErrors) process.exitCode = 1;
