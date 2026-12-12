const RSA_PSS_SALT_LENGTH = 32;

export function canonicalJson(value) {
  if (Array.isArray(value)) return `[${value.map(canonicalJson).join(',')}]`;
  if (value && typeof value === 'object') {
    return `{${Object.keys(value).sort().map(key => `${JSON.stringify(key)}:${canonicalJson(value[key])}`).join(',')}}`;
  }
  return JSON.stringify(value);
}

function decodeBase64(value, label) {
  if (typeof value !== 'string' || !value.trim()) throw new Error(`${label} is missing or malformed.`);
  try {
    const binary = atob(value.replace(/\s/g, ''));
    if (!binary.length) throw new Error('empty value');
    return Uint8Array.from(binary, character => character.charCodeAt(0));
  } catch {
    throw new Error(`${label} is not valid base64 data.`);
  }
}

function pemToSpkiBytes(pem) {
  if (typeof pem !== 'string' || !pem.includes('-----BEGIN PUBLIC KEY-----')) {
    throw new Error('The verification key must be an SPKI PEM public key.');
  }
  return decodeBase64(pem.replace(/-----BEGIN PUBLIC KEY-----|-----END PUBLIC KEY-----/g, ''), 'RSA public key');
}

export async function importVerificationKey(pem) {
  let key;
  try {
    key = await globalThis.crypto.subtle.importKey(
      'spki', pemToSpkiBytes(pem), {name: 'RSA-PSS', hash: 'SHA-256'}, false, ['verify']
    );
  } catch (error) {
    throw new Error(`Could not import the RSA verification key: ${error.message}`);
  }
  if (!key || key.constructor?.name !== 'CryptoKey' || key.type !== 'public' || key.algorithm?.name !== 'RSA-PSS' || !key.usages.includes('verify')) {
    throw new Error('The imported RSA verification key is not a usable CryptoKey.');
  }
  return key;
}

export async function verifyResponse(data, pem) {
  if (!data || typeof data !== 'object' || Array.isArray(data)) throw new Error('The signed API response is malformed.');
  const {signature, ...body} = data;
  if (!Object.keys(body).length) throw new Error('The signed API response has no signed content.');
  const key = await importVerificationKey(pem);
  const signatureBytes = decodeBase64(signature, 'Response signature');
  const message = new TextEncoder().encode(canonicalJson(body));
  try {
    // Web Crypto argument order is algorithm, CryptoKey, signature, signed data.
    return await globalThis.crypto.subtle.verify(
      {name: 'RSA-PSS', saltLength: RSA_PSS_SALT_LENGTH}, key, signatureBytes, message
    );
  } catch (error) {
    throw new Error(`Could not verify the RSA-PSS response signature: ${error.message}`);
  }
}
