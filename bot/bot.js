// Your first Yuki bot. Put your own token and server address in here, then run: node bot.js
const YukiBot = require('./yuki-bot');
const { btn } = YukiBot;

const bot = new YukiBot({
  token: process.env.BOT_TOKEN || 'YOUR-TOKEN',
  server: process.env.YUKI_SERVER || 'https://YOUR-SERVER#KEY',
});

bot.command('start', (msg) => msg.reply(`Hi ${msg.from.first_name}! Pick a color:`, [[btn('Blue', 'color:blue'), btn('Red', 'color:red')]]));
bot.onTap('color', (tap, color) => tap.edit(`You picked ${color}`));

// In a group, answer only when someone means the bot
bot.onMessage((msg) => { if (msg.forMe) return msg.reply(`You said: ${msg.text || 'something without words'}`); });

bot.start();
