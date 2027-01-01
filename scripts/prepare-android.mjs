import fs from "node:fs";
import path from "node:path";

const mode = process.argv[2] || "www";
const root = process.cwd();

function copyRecursive(src, dst) {
  if (!fs.existsSync(src)) return;
  const stat = fs.statSync(src);
  if (stat.isDirectory()) {
    fs.mkdirSync(dst, { recursive: true });
    for (const entry of fs.readdirSync(src)) {
      copyRecursive(path.join(src, entry), path.join(dst, entry));
    }
  } else {
    fs.mkdirSync(path.dirname(dst), { recursive: true });
    fs.copyFileSync(src, dst);
  }
}

if (mode === "www") {
  const wwwDir = path.join(root, "www");
  fs.rmSync(wwwDir, { recursive: true, force: true });
  fs.mkdirSync(wwwDir, { recursive: true });
  for (const item of ["index.html", "manifest.webmanifest", "sw.js", "icons"]) {
    copyRecursive(path.join(root, item), path.join(wwwDir, item));
  }
  console.log("Prepared www/ directory for Capacitor.");
}

if (mode === "android") {
  const manifestPath = path.join(root, "android", "app", "src", "main", "AndroidManifest.xml");
  if (!fs.existsSync(manifestPath)) {
    throw new Error("AndroidManifest.xml not found. Run `npx cap add android` first.");
  }
  let manifest = fs.readFileSync(manifestPath, "utf8");
  const perms = [
    "android.permission.POST_NOTIFICATIONS",
    "android.permission.VIBRATE",
    "android.permission.RECEIVE_BOOT_COMPLETED"
  ];
  for (const perm of perms) {
    if (!manifest.includes(perm)) {
      manifest = manifest.replace(
        "</manifest>",
        `    <uses-permission android:name="${perm}" />\n</manifest>`
      );
    }
  }
  fs.writeFileSync(manifestPath, manifest, "utf8");

  const gradlePath = path.join(root, "android", "app", "build.gradle");
  if (fs.existsSync(gradlePath)) {
    let gradle = fs.readFileSync(gradlePath, "utf8");
    gradle = gradle.replace(/versionCode\s+\d+/, "versionCode 200");
    gradle = gradle.replace(/versionName\s+"[^"]+"/, 'versionName "2.0.0"');
    fs.writeFileSync(gradlePath, gradle, "utf8");
  }

  const bgXmlPath = path.join(root, "android", "app", "src", "main", "res", "values", "ic_launcher_background.xml");
  fs.mkdirSync(path.dirname(bgXmlPath), { recursive: true });
  fs.writeFileSync(
    bgXmlPath,
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#007AFF</color>\n</resources>\n',
    "utf8"
  );

  console.log("Patched AndroidManifest.xml, build.gradle, and launcher background.");
}
