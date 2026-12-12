import { defineConfig } from 'vite';
import fs from 'node:fs';

const keyPath = process.env.LOCAL_TLS_KEY;
const certPath = process.env.LOCAL_TLS_CERT;
const https = keyPath && certPath
  ? { key: fs.readFileSync(keyPath), cert: fs.readFileSync(certPath) }
  : undefined;

export default defineConfig({ server: { https } });
