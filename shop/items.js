// 賣場商品清單：要新增、改價或標示售出，改這個檔案就好。
// status: "selling"（販售中）或 "sold"（已售出，會顯示在最下面並變灰）
// fb: Facebook Marketplace 商品編號（網址 marketplace/item/後面那串數字）
// spine: 書架上書背的短名稱
// img: shop/img 裡的照片檔名，沒有照片就留空
window.SHOP = {
  title: "Barry 的二手童書小舖",
  note: "小孩長大了，整理出還很好看的繪本和玩具，給需要的家庭。",
  meetup: "優先在新竹關新路附近或新竹高鐵站面交",
  items: [
    { spine: "帕可好愛", name: "PACO 帕可好愛 音樂有聲書 9 本", detail: "非洲樂、嘻哈樂、莫札特、爵士樂、交響樂、歌劇院、迪斯可、韋瓦第、銅管樂；按鍵發聲正常", price: 1900, single: 250, tag: "有聲書", fb: "1876247337021126", img: "", status: "selling" },
    { spine: "動物音樂會", name: "森林裡的動物音樂會 2 本", detail: "聽見貝多芬＋聽見莫札特，按鈕發聲書", price: 550, single: 300, tag: "有聲書", fb: "1474466241457479", img: "forest.jpg", status: "selling" },
    { spine: "我會跟著說", name: "小手觸摸隨身聽 我會跟著說 ㄅㄆㄇ＋ABC", detail: "禾流文創發聲書，按鍵發聲正常", price: 700, single: 400, tag: "有聲書", fb: "1712168730342623", img: "", status: "selling" },
    { spine: "ㄅㄆㄇ商店街", name: "KidsRead ㄅㄆㄇ商店街 2 本", detail: "聲符篇＋介、韻符篇，KidsRead 點讀書（只有書，不含點讀卡、海報、點讀筆）", price: 700, single: 400, tag: "點讀書", fb: "4725229001097503", img: "bpm-street.jpg", status: "selling" },
    { spine: "小黃點", name: "小黃點系列 6 本", detail: "小黃點、小黃點大冒險、彩色點點、點點玩聲音、點點愛塗鴉、點點玩創意", price: 1000, single: 170, tag: "繪本", fb: "1813319626450689", img: "", status: "selling" },
    { spine: "屁屁偵探", name: "屁屁偵探 7 本", detail: "遠流出版，繪本系列 7 本", price: 1000, single: 150, tag: "繪本", fb: "1151586927481631", img: "", status: "selling" },
    { spine: "賴馬繪本", name: "賴馬繪本 4 本", detail: "生氣王子、愛哭公主、朱瑞福的游泳課、勇敢小火車", price: 650, single: 180, tag: "繪本", fb: "1509096287750976", img: "", status: "selling" },
    { spine: "猜一猜我是誰", name: "賴馬繪本 2 本", detail: "猜一猜 我是誰？（附 CD）、最棒的禮物", price: 350, single: 180, tag: "繪本", fb: "1212911641260409", img: "laima2.jpg", status: "selling" },
    { spine: "小企鵝", name: "小企鵝交通工具系列 4 本", detail: "工藤紀子：搭郵輪、搭飛機、搭火車、搭巴士", price: 600, single: 170, tag: "繪本", fb: "1194722066417952", img: "penguin.jpg", status: "selling" },
    { spine: "小企鵝搭飛機", name: "小企鵝搭飛機", detail: "工藤紀子，多出來的一本", price: 150, single: null, tag: "繪本", fb: "1622921835828169", img: "penguin.jpg", status: "selling" },
    { spine: "短耳兔", name: "短耳兔 3 本", detail: "短耳兔、短耳兔考 0 分、短耳兔與小象莎莎（舊版）", price: 400, single: 150, tag: "繪本", fb: "1855916725622835", img: "rabbit.jpg", status: "selling" },
    { spine: "抱抱！", name: "抱抱！＋一起玩！", detail: "傑茲·阿波羅經典繪本 2 本", price: 300, single: 160, tag: "繪本", fb: "2396827481140254", img: "hug.jpg", status: "selling" },
    { spine: "小茱蒂", name: "小茱蒂 2 本", detail: "迪士尼幼兒繪本：掉牙齒、生日禮物", price: 300, single: 170, tag: "繪本", fb: "1141088781897515", img: "", status: "selling" },
    { spine: "大排長龍", name: "大排長龍 2 本", detail: "冰淇淋剉冰店＋爺爺義大利麵店", price: 150, single: 80, tag: "繪本", fb: "1236670195711761", img: "", status: "selling" },
    { spine: "小金魚逃走了", name: "小金魚逃走了", detail: "信誼，五味太郎", price: 120, single: null, tag: "繪本", fb: "1023050146895524", img: "", status: "selling" },
    { spine: "是誰嗯嗯", name: "是誰嗯嗯在我的頭上？", detail: "三之三", price: 100, single: null, tag: "繪本", fb: "1653956355604584", img: "", status: "selling" },
    { spine: "我愛你", name: "我愛你系列 4 本", detail: "南門書局：媽媽、爸爸、外公、外婆，我愛你", price: 350, single: 100, tag: "繪本", fb: "1751202906580657", img: "love.jpg", status: "selling" },
    { spine: "自我保護", name: "自我保護安全教育繪本 3 本", detail: "南門書局「我來保護你」：不是每個抱抱都美好、三隻小熊去郊遊、大恐龍來了", price: 300, single: 110, tag: "繪本", fb: "3636480779849680", img: "safety.jpg", status: "selling" },
    { spine: "月亮狼", name: "南門書局繪本 7 本", detail: "月亮狼、猩猩抓鳥、九百九十九隻小雞擠呀擠、小黑和小白、那隻叫做班班的怪獸、給你一個大大的吻、一隻大熊要住宿", price: 550, single: 90, tag: "繪本", fb: "1799102247815097", img: "nanmen7.jpg", status: "selling" },
    { spine: "糖糖", name: "食育繪本 2 本", detail: "糖糖的神秘任務、給我吃一口", price: 300, single: 160, tag: "繪本", fb: "1852324999349850", img: "food.jpg", status: "selling" },
    { spine: "Kitty 桌遊", name: "mideer Here, Kitty, Kitty! 桌遊", detail: "單人邏輯闖關，78 關，3 歲以上；和 YOGI 合購 450", price: 300, single: null, tag: "玩具", fb: "1699474238425630", img: "kitty.jpg", status: "selling" },
    { spine: "瑜伽卡", name: "mideer YOGI 兒童瑜伽卡", detail: "親子瑜伽遊戲，3 歲以上；和 Kitty 桌遊合購 450", price: 200, single: null, tag: "玩具", fb: "1386010070155993", img: "yogi.jpg", status: "selling" },
    { spine: "提卡音樂家族", name: "溫馨的提卡音樂家族 3 本", detail: "我也是個音樂家、尋找樂譜歷險記、搖滾派對開始囉", price: 400, single: null, tag: "有聲書", fb: "", img: "", status: "sold" }
  ]
};
