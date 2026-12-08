import fs from 'node:fs';
const p='android/app/src/main/AndroidManifest.xml';let s=fs.readFileSync(p,'utf8');if(!s.includes('android:usesCleartextTraffic'))s=s.replace('<application','<application android:usesCleartextTraffic="true"');fs.writeFileSync(p,s);
