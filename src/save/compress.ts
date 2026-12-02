import { gunzipSync, gzipSync, strFromU8, strToU8 } from 'fflate';

export function compress(text: string): Uint8Array {
  return gzipSync(strToU8(text), { level: 6 });
}

export function decompress(bytes: Uint8Array): string {
  return strFromU8(gunzipSync(bytes));
}
