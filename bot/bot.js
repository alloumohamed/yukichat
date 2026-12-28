// Your first Yuki bot. Put your own token and server address in here, then run: node bot.js
const YukiBot = require('./yuki-bot');

const bot = new YukiBot({
  token: process.env.BOT_TOKEN || 'YOUR-TOKEN',
  server: process.env.YUKI_SERVER || 'https://YOUR-SERVER#KEY',
});

bot.command('start', (msg) => msg.reply(`Hi ${msg.from.first_name}!`));
bot.onMessage((msg) => msg.reply(`You said: ${msg.text}`));

bot.start();
