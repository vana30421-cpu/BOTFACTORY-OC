#!/usr/bin/env node
// Проверяет, что все 27 игр каталога казино #28 есть в коде (кнопка + обработчик).
const fs=require('fs');
const file=process.argv[2]||'/mnt/archil/buffy/work/bf-deploy/creatorbot_topup_fixed.js';
const src=fs.readFileSync(file,'utf8');
const games=['Crash','Plinko','2x Roll','Blackjack','Видеопокер','Лимбо','Chicken','Кено','Hilo','Скретч','Мины','Башни','Рулетка','SixSeven','Колесо','Монетка','Сердца','КМН','Dice Battle','Слоты','Предикт','Fate','Русская рулетка','Эмодзи','Автомат','Lucky Row','Рыбалка'];
const keys={Crash:'cas_crash',Plinko:'cas_plinko','2x Roll':'cas_tworoll',Blackjack:'cas_blackjack','Видеопокер':'cas_videopoker','Лимбо':'cas_limbo',Chicken:'cas_chicken','Кено':'cas_keno',Hilo:'cas_hilo','Скретч':'cas_scratch','Мины':'cas_mines','Башни':'cas_tower','Рулетка':'cas_roulette',SixSeven:'cas_sixseven','Колесо':'cas_wheel','Монетка':'cas_coinflip','Сердца':'cas_hearts','КМН':'cas_rps','Dice Battle':'cas_dicebattle','Слоты':'cas_slots','Предикт':'cas_predict',Fate:'cas_fate','Русская рулетка':'cas_russianroulette','Эмодзи':'cas_emoji','Автомат':'cas_automat','Lucky Row':'cas_luckyrow','Рыбалка':'cas_fishing'};
let missing=[];
for(const g of games){const k=keys[g]; if(!src.includes(k)) missing.push(g+' ('+k+')');}
console.log('игр в каталоге: '+games.length+', без кода: '+missing.length);
if(missing.length) console.log(missing.join('\n'));
process.exit(missing.length?1:0);
