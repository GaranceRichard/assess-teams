// Generate a private, throwaway bank key and a one-day loopback certificate.
import { generateKeyPairSync, sign } from "node:crypto";
import { writeFileSync } from "node:fs";
import { join } from "node:path";

const [output] = process.argv.slice(2);
if (!output) throw new Error("Pass an existing private temporary directory");
const bytes = (hex) => Buffer.from(hex, "hex");
function tagged(tag, ...fields) {
  const body = Buffer.concat(fields);
  if (body.length < 128) return Buffer.concat([Buffer.from([tag, body.length]), body]);
  const header = Buffer.alloc(4);
  header.set([tag, 0x82]);
  header.writeUInt16BE(body.length, 2);
  return Buffer.concat([header, body]);
}
const sequence = (...fields) => tagged(0x30, ...fields);
const encodeTime = (date) =>
  tagged(
    0x18,
    Buffer.from(date.toISOString().replace(/-|:|\.\d+/g, "").replace("T", "")),
  );
const algorithm = bytes("300d06092a864886f70d01010b0500");
const name = sequence(
  tagged(0x31, sequence(bytes("0603550403"), tagged(0x0c, Buffer.from("assess.example")))),
);
const extensions = tagged(
  0xa3,
  sequence(
    sequence(
      bytes("0603551d11"),
      tagged(0x04, sequence(tagged(0x82, Buffer.from("assess.example")))),
    ),
  ),
);
const { privateKey, publicKey } = generateKeyPairSync("rsa", { modulusLength: 2048 });
const now = Date.now();
const toSign = sequence(
  bytes("a003020102"),
  bytes("020101"),
  algorithm,
  name,
  sequence(encodeTime(new Date(now - 60_000)), encodeTime(new Date(now + 86_400_000))),
  name,
  publicKey.export({ type: "spki", format: "der" }),
  extensions,
);
const signed = sequence(toSign, algorithm, tagged(0x03, bytes("00"), sign("sha256", toSign, privateKey)));
const encoded = signed.toString("base64").match(/.{1,64}/g).join("\n");
writeFileSync(join(output, "bank.crt"), `-----BEGIN CERTIFICATE-----\n${encoded}\n-----END CERTIFICATE-----\n`, { flag: "wx" });
writeFileSync(join(output, "bank.key"), privateKey.export({ type: "pkcs8", format: "pem" }), { flag: "wx" });
