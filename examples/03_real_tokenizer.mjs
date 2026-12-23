// 第 3 章：用 OpenAI 公开的 o200k_base 词表切分几段文字。
// 运行前先安装词表：npm install gpt-tokenizer@4.1.2
import {encode, decode} from 'gpt-tokenizer/encoding/o200k_base';

for (const text of ['法国的首都是巴黎。', '人工智能', 'strawberry', '1234567']) {
  const ids = encode(text);
  console.log(text, '→', ids.map(id => decode([id])).join(' | '), ' ', ids.join(' '));
}
