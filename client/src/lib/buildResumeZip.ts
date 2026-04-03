import JSZip from "jszip";

const rawModules = import.meta.glob(
  [
    "../../../app.py",
    "../../../requirements.txt",
    "../../../README.md",
    "../../../QUICKSTART.md",
    "../../../IMPLEMENTATION_GUIDE.md",
    "../../../PROJECT_SUMMARY.md",
    "../../../core/**/*.py",
    "../../../data/**/*",
    "../../../outputs/cache/.gitkeep",
  ],
  { eager: true, query: "?raw", import: "default" },
) as Record<string, string>;

function zipRelativePath(importMetaUrl: string): string {
  return importMetaUrl.replace(/^\.\.\/\.\.\/\.\.\//, "");
}

export async function buildResumeIntelligenceZip(): Promise<Blob> {
  const zip = new JSZip();
  for (const [key, content] of Object.entries(rawModules)) {
    if (typeof content !== "string") continue;
    const rel = zipRelativePath(key);
    if (rel.includes("node_modules")) continue;
    zip.file(rel, content);
  }
  return zip.generateAsync({ type: "blob" });
}
