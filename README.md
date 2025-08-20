# docucloak

**docucloak** hides secret messages inside normal-looking documents by using invisible Unicode characters.  
The goal is a minimal proof-of-concept: a host document + secret text → cloaked doc, which can be decoded reliably.

---

## 🚀 MVP Definition of Done
- A document containing a hidden message can be pasted into GPT (or another decoder).
- GPT successfully detects the hidden stream and reconstructs the original secret.
- Works on at least TXT and DOCX host files.

---

## 📂 Repo Layout
- `src/encoder.py` → hides a secret in a host doc.
- `examples/` → sample host docs with/without hidden messages.
- `tests/` → unit tests for encoding, decoding, end-to-end flow.

---

## 🔑 How It Works
- Uses zero-width Unicode characters (ZWSP, ZWNJ, ZWJ) to encode bits.
- A small **header** (encoded invisibly) contains instructions and payload length.
- The rest of the invisible stream is the payload.

---

## 🛠️ Roadmap
- [x] MVP: Zero-width encoding with header + payload
- [ ] Add compression for larger secrets
- [ ] Support multi-doc chunking
- [ ] Explore font/glyph-based hiding for Phase 2
