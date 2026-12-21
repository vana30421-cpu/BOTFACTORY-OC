#!/usr/bin/env node
// Ежедневный план продвижения Creator.
// Запуск: node tools/marketing-daily.cjs
// Пишет план в ai/marketing/YYYY-MM-DD.md (дата по МСК).
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const OUT_DIR = path.join(ROOT, 'ai', 'marketing');

function mskDate(d = new Date()) {
    const ms = d.getTime() + 3 * 60 * 60 * 1000;
    const nd = new Date(ms);
    const y = nd.getUTCFullYear();
    const m = String(nd.getUTCMonth() + 1).padStart(2, '0');
    const day = String(nd.getUTCDate()).padStart(2, '0');
    return `${y}-${m}-${day}`;
}

const date = mskDate();
const botLink = 'https://t.me/BotFactory_Creator_Bot';
const channel = '@BotFactoryCRnew';

// Ротация идей по дню (простая, без внешних зависимостей).
const dayNum = new Date(date + 'T00:00:00Z').getUTCDay(); // 0..6

const postIdeas = [
    {
        title: 'Создание бота за минуты',
        text: 'Хотите запустить своего Telegram-бота без программирования? BotFACTORY позволяет создать бота за пару минут: выберите шаблон, настройте и запустите. Попробуйте уже сегодня.',
        time: '10:00',
    },
    {
        title: 'Автоматизация и удобство',
        text: 'Боты BotFACTORY работают 24/7: принимают заявки, выдают товары, ведут статистику. Один раз настроили — и забыли про рутину. Подключайте интеграции в пару кликов.',
        time: '14:00',
    },
    {
        title: 'Сообщество и поддержка',
        text: 'В BotFACTORY есть живая поддержка и база знаний. Если застряли на настройке — пишите в чат, поможем. Канал ' + channel + ' — новости и советы по ботам.',
        time: '19:00',
    },
];

const inviteIdeas = [
    'Пригласите друга по реферальной ссылке: оба получат бонус на баланс бота. Поделитесь ссылкой из кабинета.',
    'Розыгрыш среди подписчиков канала: 3 случайных участника получат месяц хостинга бесплатно. Условия — в посте-анонсе.',
];

const promoIdeas = [
    'Акция недели: скидка 20% на первый бот при пополнении баланса от 500 ₽. Промокод WEEK20 в кабинете.',
    'Бесплатный пробный период хостинга на 7 дней для новых пользователей. Подключите в разделе «Хостинг».',
];

const post = postIdeas[dayNum % postIdeas.length];
const invite = inviteIdeas[dayNum % inviteIdeas.length];
const promo = promoIdeas[dayNum % promoIdeas.length];

function utm(content) {
    return `${botLink}?utm_source=telegram&utm_medium=channel&utm_campaign=${date}&utm_content=${content}`;
}

const lines = [];
lines.push(`# План продвижения BotFACTORY — ${date}`);
lines.push('');
lines.push(`Канал: ${channel}`);
lines.push(`Бот: ${botLink}`);
lines.push('');
lines.push('## Посты для канала (готовы к отправке)');
lines.push('');
for (let i = 0; i < 3; i++) {
    const p = postIdeas[(dayNum + i) % postIdeas.length];
    lines.push(`### Пост ${i + 1} — ${p.time} МСК`);
    lines.push('');
    lines.push(p.text);
    lines.push('');
    lines.push(`Ссылка: ${utm('post' + (i + 1))}`);
    lines.push('');
}
lines.push('## Идеи приглашений в бот');
lines.push('');
lines.push(`1. ${invite}`);
lines.push(`2. ${inviteIdeas[(dayNum + 1) % inviteIdeas.length]}`);
lines.push('');
lines.push('## Акция / повод зайти');
lines.push('');
lines.push(promo);
lines.push('');
lines.push('## UTM-метки');
lines.push('');
lines.push(`- post1: ${utm('post1')}`);
lines.push(`- post2: ${utm('post2')}`);
lines.push(`- post3: ${utm('post3')}`);
lines.push(`- invite: ${utm('invite')}`);
lines.push(`- promo: ${utm('promo')}`);
lines.push('');
lines.push('> Тексты подготовлены для ручной публикации владельцем. Автопостов нет.');

fs.mkdirSync(OUT_DIR, { recursive: true });
const outPath = path.join(OUT_DIR, `${date}.md`);
fs.writeFileSync(outPath, lines.join('\n') + '\n', 'utf8');
console.log('Marketing plan written:', path.relative(ROOT, outPath));