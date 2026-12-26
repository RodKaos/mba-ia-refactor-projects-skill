const crypto = require("crypto");

const KEY_LENGTH = 32;

function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString("hex");
  const hash = crypto.scryptSync(String(password), salt, KEY_LENGTH).toString("hex");
  return `${salt}:${hash}`;
}

function verifyPassword(password, stored) {
  if (!stored || !stored.includes(":")) {
    return stored === password;
  }
  const [salt, hash] = stored.split(":");
  const candidate = crypto.scryptSync(String(password), salt, KEY_LENGTH).toString("hex");
  return crypto.timingSafeEqual(Buffer.from(hash, "hex"), Buffer.from(candidate, "hex"));
}

module.exports = { hashPassword, verifyPassword };
