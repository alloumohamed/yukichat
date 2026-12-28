'use strict';
// A small library for Yuki bots. One file, no installs, Node.js 18 or newer. Guide: README.md
const crypto = require('node:crypto'), fs = require('node:fs'), path = require('node:path'), http = require('node:http'), https = require('node:https'), tls = require('node:tls');

/** Connects to servers that use their own key (https://address#fingerprint) and checks that key before anything is sent. */
function pinned(u, pin) {
  return new Promise((ok, no) => {
    const s = tls.connect({ host: u.hostname, port: u.port || 443, rejectUnauthorized: false }, () => {
      const cert = s.getPeerCertificate().raw, key = cert && new crypto.X509Certificate(cert).publicKey.export({ type: 'spki', format: 'der' });
      if (key && crypto.createHash('sha256').update(key).digest('base64url') === pin) { s.setTimeout(0); s.removeAllListeners('timeout'); ok(s); } else { s.destroy(); no(new Error("The server's key does not match the address. Copy the address again.")); }
    });
    s.setTimeout(15000, () => s.destroy(new Error('The server does not answer'))); s.on('error', no);
  });
}

const pause = (ms) => new Promise((r) => setTimeout(r, ms));

class YukiBot {
  /** parallel: how many chats are answered at the same time. Messages of one chat always go one after the other. */
  constructor({ token, server, parallel = 50 }) {
    if (!token || !server) throw new Error('A bot needs a token and the server address');
    const [address, pin] = server.trim().split('#'); this.base = `${address.replace(/\/+$/, '')}/bot${token}/`; this.pin = pin; this.commands = new Map(); this.running = false; this.parallel = Math.max(1, parallel); this.chats = new Map(); this.busy = 0; this.line = []; this.hold = 0;
    // connections stay open for the next request, which saves time on every answer
    this.agent = pin ? new http.Agent({ keepAlive: true }) : new (address.startsWith('https:') ? https : http).Agent({ keepAlive: true });
    if (pin) this.agent.createConnection = (_, done) => { pinned(new URL(this.base), pin).then((s) => done(null, s), done); };
    this.messageHandler = this.buttonHandler = this.joinHandler = this.leaveHandler = async () => {}; this.errorHandler = (e) => console.error('Bot error:', e.message);
  }
  async get(filePath) {
    const u = new URL(this.base.replace(/\/bot(?=[^/]*\/$)/, '/file/bot') + filePath);
    return new Promise((ok, no) => {
      const r = (u.protocol === 'https:' && !this.pin ? https : http).get(u, { agent: this.agent, ...(this.pin ? { protocol: 'http:' } : {}) }, (res) => {
        if (res.statusCode === 302) { res.resume(); return https.get(res.headers.location, (x) => collect(x)).on('error', no); } collect(res);
        function collect(x) { const b = []; x.on('data', (d) => b.push(d)); x.on('end', () => (x.statusCode === 200 ? ok(Buffer.concat(b)) : no(new Error(`The file could not be loaded (${x.statusCode})`)))); x.on('error', no); }
      }); r.setTimeout(70000, () => r.destroy(new Error('The server does not answer'))); r.on('error', no);
    });
  }
  /** Calls any method of the API. A Buffer in the parameters is sent as a file. */
  async call(method, params = {}) {
    const u = new URL(this.base + method), headers = {}; let body; const file = Object.values(params).some(Buffer.isBuffer);
    if (file) {
      const line = `yuki${crypto.randomBytes(12).toString('hex')}`, parts = [];
      for (const [k, v] of Object.entries(params)) if (v != null) { const f = Buffer.isBuffer(v); parts.push(`--${line}\r\nContent-Disposition: form-data; name="${k}"${f ? `; filename="${(v.fileName || 'file').replace(/["\r\n]/g, '_')}"\r\nContent-Type: application/octet-stream` : ''}\r\n\r\n`, f ? v : typeof v === 'object' ? JSON.stringify(v) : String(v), '\r\n'); }
      body = Buffer.concat([...parts, `--${line}--\r\n`].map((x) => Buffer.from(x))); headers['content-type'] = `multipart/form-data; boundary=${line}`;
    } else { body = Buffer.from(JSON.stringify(params)); headers['content-type'] = 'application/json'; }
    headers['content-length'] = body.length;
    for (let tries = 1; ; tries++) {
      while (this.hold > Date.now()) await pause(this.hold - Date.now());
      try { return await this.ask(u, headers, body); }
      catch (e) {
        if (e.stale && tries < 10) continue; // the server had just closed this connection, so nothing arrived
        if (e.code !== 429 || !(e.wait <= 30) || tries >= 10) throw e; // too many requests: wait as long as the server says, then send it again
        this.hold = Math.max(this.hold, Date.now() + e.wait * 1000);
      }
    }
  }
  async ask(u, headers, body) {
    const text = await new Promise((ok, no) => {
      const r = (u.protocol === 'https:' && !this.pin ? https : http).request(u, { method: 'POST', headers, agent: this.agent, ...(this.pin ? { protocol: 'http:' } : {}) }, (res) => { const b = []; res.on('data', (d) => b.push(d)); res.on('end', () => ok(Buffer.concat(b).toString())); res.on('error', no); });
      r.setTimeout(70000, () => r.destroy(new Error('The server does not answer'))); r.on('error', (e) => no(r.reusedSocket && e.code === 'ECONNRESET' ? Object.assign(e, { stale: true }) : e)); r.end(body);
    });
    let a; try { a = JSON.parse(text); } catch { throw new Error(`The server did not answer like a Yuki server (${text.slice(0, 80)})`); }
    if (!a.ok) throw Object.assign(new Error(a.description), { code: a.error_code, wait: a.parameters?.retry_after });
    return a.result;
  }
  send(chatId, text, more = {}) { return this.call('sendMessage', { chat_id: chatId, text, ...more }); }
  /** A file from your disk: bot.sendPhoto(chatId, YukiBot.file('cat.jpg')) */
  static file(name) { return Object.assign(fs.readFileSync(name), { fileName: path.basename(name) }); }
  // Each takes YukiBot.file('...'), an https link or a file_id, and { caption } if you like
  sendPhoto(chatId, photo, more = {}) { return this.call('sendPhoto', { chat_id: chatId, photo, ...more }); }
  sendVideo(chatId, video, more = {}) { return this.call('sendVideo', { chat_id: chatId, video, ...more }); }
  sendAudio(chatId, audio, more = {}) { return this.call('sendAudio', { chat_id: chatId, audio, ...more }); }
  sendVoice(chatId, voice, more = {}) { return this.call('sendVoice', { chat_id: chatId, voice, ...more }); }
  sendDocument(chatId, document, more = {}) { return this.call('sendDocument', { chat_id: chatId, document, ...more }); }
  sendSticker(chatId, sticker, more = {}) { return this.call('sendSticker', { chat_id: chatId, sticker, ...more }); }
  sendLocation(chatId, latitude, longitude, more = {}) { return this.call('sendLocation', { chat_id: chatId, latitude, longitude, ...more }); }
  sendPoll(chatId, question, options) { return this.call('sendPoll', { chat_id: chatId, question, options }); }
  /** 2 to 10 files at once: sendAlbum(chatId, [{ photo: file }, { video: file, caption: 'Hi' }]) */
  sendAlbum(chatId, list) {
    const files = {}, media = list.map(({ caption, ...x }, i) => { const [type, v] = Object.entries(x)[0]; if (Buffer.isBuffer(v)) files[`file${i}`] = v; return { type, media: Buffer.isBuffer(v) ? `attach://file${i}` : v, caption }; });
    return this.call('sendMediaGroup', { chat_id: chatId, media, ...files });
  }
  edit(chatId, messageId, text, more = {}) { return this.call('editMessageText', { chat_id: chatId, message_id: messageId, text, ...more }); }
  delete(chatId, messageId) { return this.call('deleteMessage', { chat_id: chatId, message_id: messageId }); }
  react(chatId, messageId, emoji) { return this.call('setMessageReaction', { chat_id: chatId, message_id: messageId, reaction: emoji ? [{ type: 'emoji', emoji }] : [] }); }
  /** Removes someone from a group. The bot must be a group admin. */
  kick(chatId, userId) { return this.call('banChatMember', { chat_id: chatId, user_id: userId }); }
  promote(chatId, userId, admin = true) { return this.call('promoteChatMember', { chat_id: chatId, user_id: userId, can_manage_chat: admin }); }
  async isAdmin(chatId, userId) { return ['creator', 'administrator'].includes((await this.call('getChatMember', { chat_id: chatId, user_id: userId })).status); }
  /** Downloads a file that someone sent: await bot.download(msg.photo[0].file_id) gives a Buffer */
  async download(fileId) { return this.get((await this.call('getFile', { file_id: fileId })).file_path); }

  /** command('start', async (msg, args) => {}) runs for /start */
  command(name, run) { this.commands.set(name.toLowerCase(), run); return this; }
  /** Every message that is not one of your commands */
  onMessage(run) { this.messageHandler = run; return this; }
  /** A tap on a button: onButton(async (data, query) => {}). Return a text to show it to the person. */
  onButton(run) { this.buttonHandler = run; return this; }
  /** Someone came into or left a group: onJoin(async (user, msg) => {}) */
  onJoin(run) { this.joinHandler = run; return this; }
  onLeave(run) { this.leaveHandler = run; return this; }
  onError(run) { this.errorHandler = run; return this; }

  /** Handles one update. Use it yourself when your bot gets its updates by webhook. */
  async handle(update) {
    try {
      const m = update.message, q = update.callback_query;
      if (q) { const text = await this.buttonHandler(q.data, q); await this.call('answerCallbackQuery', { callback_query_id: q.id, ...(typeof text === 'string' ? { text } : {}) }); }
      else if (m) {
        const reply = (text, more) => this.send(m.chat.id, text, more), c = /^\/(\w+)(?:@\w+)?(?:\s+([\s\S]*))?$/.exec(m.text || ''), run = c && this.commands.get(c[1].toLowerCase());
        if (m.new_chat_members) { for (const u of m.new_chat_members) await this.joinHandler(u, { ...m, reply }); return; } if (m.left_chat_member) return void await this.leaveHandler(m.left_chat_member, { ...m, reply });
        if (run) await run({ ...m, reply }, c[2] || ''); else await this.messageHandler({ ...m, reply });
      }
    } catch (e) { this.errorHandler(e); }
  }
  /** Answers many chats at once, but the messages of one chat in their order */
  take(update) {
    const id = (update.message || update.callback_query?.message)?.chat?.id ?? 0, l = this.chats.get(id);
    if (l) return void l.push(update); this.chats.set(id, [update]); this.line.push(id); this.next();
  }
  next() {
    while (this.busy < this.parallel && this.line.length) {
      const id = this.line.shift(), l = this.chats.get(id); this.busy++;
      this.handle(l[0]).finally(() => { this.busy--; l.shift(); if (l.length) this.line.push(id); else this.chats.delete(id); this.next(); });
    }
  }
  async start() {
    this.running = true; let offset = 0; const me = await this.call('getMe'); console.log(`@${me.username} is running`);
    while (this.running) {
      try { for (const u of await this.call('getUpdates', { offset, timeout: 30 })) { offset = u.update_id + 1; this.take(u); } while (this.line.length) await pause(20); }
      catch (e) { if (e.code === 401) throw e; this.errorHandler(e); await new Promise((r) => setTimeout(r, (e.wait || 3) * 1000)); }
    }
    while (this.chats.size) await pause(20); this.agent.destroy();
  }
  /** Takes no new messages and finishes the ones it has */
  stop() { this.running = false; }
}
module.exports = YukiBot;
