"""A small library for Yuki bots. One file, no installs, Python 3.8 or newer. Guide: README.md"""
import base64, collections, hashlib, http.client, json, os, re, secrets, ssl, threading, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

class BotError(Exception):
    def __init__(self, text, code=0, wait=3):
        super().__init__(text); self.code, self.wait = code, wait

class File(bytes):
    """A file from your disk: bot.send_photo(chat_id, File.open("cat.jpg"))"""
    name = "file"
    @classmethod
    def open(cls, path):
        with open(path, "rb") as f: x = cls(f.read())
        x.name = os.path.basename(path); return x

class Message(dict):
    def __init__(self, data, bot): super().__init__(data); self.bot = bot
    @property
    def text(self): return self.get("text", "")
    def reply(self, text, **more): return self.bot.send(self["chat"]["id"], text, **more)

class YukiBot:
    def __init__(self, token, server, parallel=16):
        """parallel: how many chats are answered at the same time, each in its own thread. Messages of one chat always go one after the other."""
        self.parallel, self.hold, self.chats, self.lock, self.pool = max(1, parallel), 0, {}, threading.Lock(), None
        address, _, self.pin = server.strip().partition("#"); self.url = urlsplit(address.rstrip("/")); self.path = f"{self.url.path}/bot{token}/"
        self.commands, self.on_message, self.on_button, self.running = {}, lambda m: None, lambda data, query: None, False
        self.on_join = self.on_leave = lambda user, msg: None

    def _connect(self):
        host, port = self.url.hostname, self.url.port
        if self.url.scheme == "http": return http.client.HTTPConnection(host, port, timeout=70)
        if not self.pin: return http.client.HTTPSConnection(host, port, timeout=70)
        # The server uses its own key: check it before anything is sent.
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        c = http.client.HTTPSConnection(host, port, timeout=70, context=ctx); c.connect(); cert = c.sock.getpeercert(True)
        i = cert.find(bytes.fromhex("3059301306072a8648ce3d020106082a8648ce3d030107034200")); key = cert[i:i + 91] if i >= 0 else b""
        if not secrets.compare_digest(base64.urlsafe_b64encode(hashlib.sha256(key).digest()).decode().rstrip("="), self.pin):
            c.close(); raise BotError("The server's key does not match the address. Copy the address again.")
        return c

    def call(self, method, **params):
        """Calls any method of the API. Bytes in the parameters are sent as a file."""
        params = {k: v for k, v in params.items() if v is not None}
        if any(isinstance(v, bytes) for v in params.values()):
            line, body = "yuki" + secrets.token_hex(12), b""
            for k, v in params.items():
                f = isinstance(v, bytes); head = '; filename="%s"\r\nContent-Type: application/octet-stream' % re.sub(r'["\r\n]', "_", getattr(v, "name", "file")) if f else ""
                body += f'--{line}\r\nContent-Disposition: form-data; name="{k}"{head}\r\n\r\n'.encode() + (v if f else (json.dumps(v) if isinstance(v, (dict, list)) else str(v)).encode()) + b"\r\n"
            body += f"--{line}--\r\n".encode(); kind = f"multipart/form-data; boundary={line}"
        else: body, kind = json.dumps(params).encode(), "application/json"
        for tries in range(1, 11):
            while self.hold > time.monotonic(): time.sleep(max(0, self.hold - time.monotonic()))
            try: return self._ask(method, body, kind)
            except BotError as e: # too many requests: wait as long as the server says, then send it again
                if e.code != 429 or not e.wait or e.wait > 30 or tries == 10: raise
                self.hold = max(self.hold, time.monotonic() + e.wait)
    def _ask(self, method, body, kind):
        c = self._connect()
        try: c.request("POST", self.path + method, body, {"Content-Type": kind}); a = json.loads(c.getresponse().read())
        finally: c.close()
        if not a.get("ok"): raise BotError(a.get("description"), a.get("error_code"), a.get("parameters", {}).get("retry_after", 0))
        return a["result"]
    def send(self, chat_id, text, **more): return self.call("sendMessage", chat_id=chat_id, text=text, **more)

    # Each takes File.open("..."), an https link or a file_id, and caption="..." if you like
    def send_photo(self, chat_id, photo, **more): return self.call("sendPhoto", chat_id=chat_id, photo=photo, **more)
    def send_video(self, chat_id, video, **more): return self.call("sendVideo", chat_id=chat_id, video=video, **more)
    def send_audio(self, chat_id, audio, **more): return self.call("sendAudio", chat_id=chat_id, audio=audio, **more)
    def send_voice(self, chat_id, voice, **more): return self.call("sendVoice", chat_id=chat_id, voice=voice, **more)
    def send_document(self, chat_id, document, **more): return self.call("sendDocument", chat_id=chat_id, document=document, **more)
    def send_sticker(self, chat_id, sticker, **more): return self.call("sendSticker", chat_id=chat_id, sticker=sticker, **more)
    def send_location(self, chat_id, latitude, longitude, **more): return self.call("sendLocation", chat_id=chat_id, latitude=latitude, longitude=longitude, **more)
    def send_poll(self, chat_id, question, options): return self.call("sendPoll", chat_id=chat_id, question=question, options=options)
    def send_album(self, chat_id, items):
        """2 to 10 files at once: send_album(chat_id, [{"photo": file}, {"video": file, "caption": "Hi"}])"""
        files, media = {}, []
        for i, x in enumerate(items):
            kind = next(k for k in x if k != "caption"); v = x[kind]
            if isinstance(v, bytes): files[f"file{i}"] = v; v = f"attach://file{i}"
            media.append({"type": kind, "media": v, "caption": x.get("caption", "")})
        return self.call("sendMediaGroup", chat_id=chat_id, media=media, **files)
    def edit(self, chat_id, message_id, text, **more): return self.call("editMessageText", chat_id=chat_id, message_id=message_id, text=text, **more)
    def delete(self, chat_id, message_id): return self.call("deleteMessage", chat_id=chat_id, message_id=message_id)
    def react(self, chat_id, message_id, emoji): return self.call("setMessageReaction", chat_id=chat_id, message_id=message_id, reaction=[{"type": "emoji", "emoji": emoji}] if emoji else [])
    def kick(self, chat_id, user_id):
        """Removes someone from a group. The bot must be a group admin."""
        return self.call("banChatMember", chat_id=chat_id, user_id=user_id)
    def promote(self, chat_id, user_id, admin=True): return self.call("promoteChatMember", chat_id=chat_id, user_id=user_id, can_manage_chat=admin)
    def is_admin(self, chat_id, user_id): return self.call("getChatMember", chat_id=chat_id, user_id=user_id)["status"] in ("creator", "administrator")

    def command(self, name):
        def add(f): self.commands[name.lower()] = f; return f
        return add
    def message(self, f): self.on_message = f; return f
    def join(self, f): self.on_join = f; return f
    def leave(self, f): self.on_leave = f; return f
    def button(self, f): self.on_button = f; return f

    def handle(self, update):
        q, m = update.get("callback_query"), update.get("message")
        if q:
            text = self.on_button(q.get("data"), q); self.call("answerCallbackQuery", callback_query_id=q["id"], text=text if isinstance(text, str) else None)
        elif m:
            m = Message(m, self)
            for u in m.get("new_chat_members", []): self.on_join(u, m)
            if "left_chat_member" in m: self.on_leave(m["left_chat_member"], m)
            if "new_chat_members" in m or "left_chat_member" in m: return
            c = re.match(r"/(\w+)(?:@\w+)?(?:\s+(.*))?$", m.text, re.S); run = c and self.commands.get(c[1].lower())
            run(m, c[2] or "") if run else self.on_message(m)
    def _take(self, update):
        """Answers many chats at once, but the messages of one chat in their order"""
        chat = ((update.get("message") or (update.get("callback_query") or {}).get("message") or {}).get("chat") or {}).get("id", 0)
        with self.lock:
            if chat in self.chats: self.chats[chat].append(update); return
            self.chats[chat] = collections.deque([update])
        self.pool.submit(self._work, chat)
    def _work(self, chat):
        try: self.handle(self.chats[chat][0])
        except Exception as e: print("Bot error:", e, flush=True)
        with self.lock:
            self.chats[chat].popleft()
            if not self.chats[chat]: del self.chats[chat]; return
        self.pool.submit(self._work, chat) # the others get their turn first
    def start(self):
        self.pool = ThreadPoolExecutor(self.parallel); self.running, offset = True, 0; print(f"@{self.call('getMe')['username']} is running", flush=True)
        while self.running:
            try:
                for u in self.call("getUpdates", offset=offset, timeout=30):
                    offset = u["update_id"] + 1; self._take(u)
                while len(self.chats) > self.parallel: time.sleep(.02)
            except BotError as e:
                if e.code == 401: raise
                print("Bot error:", e, flush=True); time.sleep(e.wait or 3)
            except (OSError, ValueError, http.client.HTTPException) as e: print("Bot error:", e, flush=True); time.sleep(3)
