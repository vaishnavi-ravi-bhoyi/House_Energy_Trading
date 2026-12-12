import test from 'node:test';
import assert from 'node:assert/strict';
import {canonicalJson, verifyResponse} from './signature.js';

assert.ok(globalThis.crypto?.subtle, 'Node test runtime must provide Web Crypto');

test('imports PEM as a CryptoKey and verifies an RSA-PSS SHA-256 response', async () => {
  const pair = await crypto.subtle.generateKey({name:'RSA-PSS',modulusLength:2048,publicExponent:new Uint8Array([1,0,1]),hash:'SHA-256'}, true, ['sign','verify']);
  const body = {submission_id:'test-1', totals:{used:4,generated:5}, houses:[{house:'A',net_usage:1}]};
  const signed = new TextEncoder().encode(canonicalJson(body));
  const signature = await crypto.subtle.sign({name:'RSA-PSS',saltLength:32}, pair.privateKey, signed);
  const spki = await crypto.subtle.exportKey('spki', pair.publicKey);
  const pem = `-----BEGIN PUBLIC KEY-----\n${Buffer.from(spki).toString('base64')}\n-----END PUBLIC KEY-----`;
  const response = {...body, signature:Buffer.from(signature).toString('base64')};
  assert.equal(await verifyResponse(response, pem), true);
  assert.equal(await verifyResponse({...response, totals:{used:400,generated:5}}, pem), false);
});

test('rejects malformed verification keys and signatures', async () => {
  await assert.rejects(verifyResponse({value:1,signature:'AQ=='}, 'not a PEM'), /SPKI PEM/);
  await assert.rejects(verifyResponse({value:1,signature:'%%%'} , '-----BEGIN PUBLIC KEY-----\nAQ==\n-----END PUBLIC KEY-----'), /Could not import/);
});
