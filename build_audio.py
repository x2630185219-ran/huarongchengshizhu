#!/usr/bin/env python3
# 生成 audio.html：剪辑音频挑选工具（分类数据 -> 静态页面）
import json, pathlib, base64

# 数据结构: 用途 -> 情绪 -> 风格 [名称, 英文搜索词, BPM, 乐器, 适用画面, 剪辑建议]
DATA = [
 ("宣传片","🎬","城市、企业、品牌形象片",[
  ("震撼",[
    ("史诗管弦开场","epic cinematic orchestra trailer","90-120","管弦乐+太鼓","航拍全景、城市天际线开场","在片名/logo 出现处对齐重音卡点"),
    ("工业鼓点推进","industrial drums powerful corporate","110-130","重鼓+合成器低音","工厂、生产线、工程机械","鼓点与机器动作、转场同步剪辑"),
    ("合唱升华结尾","epic choir uplifting cinematic","80-100","合唱+弦乐","结尾升华、口号落版","合唱进入点放在情绪最高潮画面"),
  ]),
  ("大气",[
    ("航拍钢琴弦乐","cinematic piano strings inspiring","70-90","钢琴+弦乐","山川湖海、城市航拍","长镜头配渐强段落，避免频繁切歌"),
    ("企业形象稳重","corporate inspiring piano business","90-110","钢琴+轻打击乐","办公楼、团队工作、会议","旁白段落把音量压到人声的 20%"),
    ("品牌故事叙事","emotional storytelling piano documentary","60-80","钢琴+大提琴","人物访谈、品牌历程","访谈原声处用音频闪避自动降音量"),
  ]),
  ("科技感",[
    ("未来电子脉冲","futuristic technology electronic pulse","110-128","合成器+电子鼓","芯片、数据、智能设备","数据流动画与节拍同步"),
    ("极简高级科技","minimal tech corporate ambient","90-110","氛围垫音+拨弦","产品特写、发布会","留白多，适合配字幕信息"),
    ("AI 智能感","artificial intelligence digital ambient","80-100","电子氛围+钢琴点缀","AI、机器人、软件界面","界面动效出现时加轻微音效层"),
  ]),
  ("温情",[
    ("温暖家庭叙事","warm emotional family piano","60-80","钢琴+吉他","家庭、社区、公益画面","结尾用淡出，不要戛然而止"),
    ("希望与梦想","hopeful inspiring acoustic","80-100","木吉他+弦乐","创业、成长、奋斗故事","副歌段落配人物笑脸特写"),
    ("岁月回忆","nostalgic memories piano strings","60-75","钢琴+小提琴","老照片、历史回顾","可叠加轻微黑胶底噪增加年代感"),
  ]),
  ("热血",[
    ("奋斗冲刺","motivational rock energetic","130-150","电吉他+架子鼓","团队冲刺、比赛、攻坚","快切镜头踩鼓点，2-4 拍一切"),
    ("胜利凯旋","triumphant victory orchestra","100-120","铜管+管弦","颁奖、夺冠、项目交付","凯旋段落留给最后一个镜头"),
    ("青春无畏","youth energetic pop rock","120-140","流行摇滚","校园、青年活动","适合加口号字幕卡点"),
  ]),
 ]),
 ("婚礼","💍","婚礼跟拍、婚纱照、求婚视频",[
  ("温柔",[
    ("钢琴独奏誓言","romantic wedding piano solo","60-75","钢琴独奏","誓言、交换戒指、特写","誓言原声时音乐只做底，音量 -18dB 左右"),
    ("弦乐四重奏","wedding string quartet romantic","65-80","小提琴+大提琴","仪式入场、教堂婚礼","入场步伐与乐句呼吸对齐"),
    ("吉他弹唱感","acoustic guitar love song instrumental","75-90","木吉他","草坪婚礼、日常甜蜜片段","适合混剪生活片段"),
  ]),
  ("浪漫",[
    ("梦幻氛围","dreamy romantic ambient piano","60-80","钢琴+氛围垫音","婚纱照慢动作、夕阳镜头","慢动作配长音，画面更梦幻"),
    ("法式浪漫","french romantic accordion cafe","80-100","手风琴+吉他","法式街景、咖啡馆约会","适合复古滤镜画面"),
    ("星空告白","romantic night piano stars","55-70","钢琴+合成器星光感","夜景、求婚、告白","告白关键句前留 1 秒静默更动人"),
  ]),
  ("欢快",[
    ("接亲热闹","happy wedding celebration upbeat","110-130","尤克里里+拍手","接亲游戏、堵门环节","笑声处可短暂压低音乐"),
    ("派对舞曲","wedding party dance pop","120-128","流行舞曲","晚宴派对、after party","踩点切镜，保留现场欢呼声"),
    ("甜蜜日常","sweet ukulele happy love","95-115","尤克里里+口哨","情侣日常、旅行片段","适合竖屏短视频混剪"),
  ]),
  ("庄重",[
    ("教堂管风琴","church organ wedding ceremony","60-75","管风琴","教堂仪式、宣誓","只用于仪式段落，勿全程铺满"),
    ("古典进行曲","classical wedding march orchestra","70-85","管弦乐","新娘入场","入场门打开瞬间对齐乐句开始"),
    ("中式喜庆","chinese wedding traditional festive","90-110","唢呐+民族打击乐","中式婚礼、拜堂","唢呐段落音量注意别盖过人声"),
  ]),
  ("复古",[
    ("爵士老歌感","vintage jazz romantic wedding","80-100","爵士钢琴+萨克斯","复古婚纱、老上海风","配胶片颗粒滤镜效果翻倍"),
    ("黑胶慢摇","lofi vinyl romantic slow","65-80","Lo-fi+黑胶底噪","日常记录、胶片感混剪","适合 15-30 秒短片"),
    ("民谣清新","folk acoustic wedding fresh","85-105","民谣吉他+口琴","森系婚礼、户外仪式","自然环境音可与音乐叠加"),
  ]),
 ]),
 ("快剪/Vlog","⚡","短视频快剪、日常 Vlog、探店打卡",[
  ("卡点燃",[
    ("电子卡点","phonk drift energetic beat","130-150","Phonk+重低音","汽车、潮流穿搭、街头","每个重音切一个镜头"),
    ("鼓点快剪","fast drums beat sync editing","128-140","电子鼓+合成器","旅行快剪、城市打卡","提前在波形上标记节拍点"),
    ("摇滚冲刺","energetic rock fast cut","140-160","摇滚乐队","运动、挑战、极限画面","结尾留一个定格镜头收尾"),
  ]),
  ("欢快",[
    ("阳光日常","happy upbeat ukulele vlog","100-120","尤克里里+拍手","日常 Vlog、探店","口播段落自动闪避降音量"),
    ("流行轻快","cheerful pop instrumental vlog","110-125","流行电子","购物、开箱、生活记录","开箱瞬间对齐副歌进入点"),
    ("搞怪可爱","funny cute quirky music","110-130","拨弦+木琴","宠物、搞笑日常","笑点处可加停顿音效"),
  ]),
  ("清新",[
    ("夏日微风","summer fresh acoustic breeze","90-110","木吉他+口哨","海边、夏日出行","海浪环境音叠加更沉浸"),
    ("咖啡馆日常","cafe jazz chill vlog","80-95","爵士钢琴","咖啡馆、书店、慢生活","适合长镜头不切碎"),
    ("Lo-fi 放松","lofi chill beats study vlog","70-85","Lo-fi 鼓点+钢琴","学习、居家、夜晚日常","循环段落注意无缝衔接"),
  ]),
  ("旅行感",[
    ("公路旅行","road trip indie folk travel","100-120","独立民谣","自驾、公路、沿途风景","车窗镜头配副歌最有感觉"),
    ("异域探索","world music travel adventure","95-115","民族乐器+打击乐","异国街头、集市","保留当地环境声做层次"),
    ("山野自由","free spirit acoustic mountains","85-105","吉他+口琴","登山、露营、徒步","登顶镜头配音乐渐强"),
  ]),
 ]),
 ("企业/产品","🏢","产品广告、企业介绍、发布会",[
  ("高级感",[
    ("奢侈品极简","luxury minimal elegant piano","60-80","钢琴+弦乐拨奏","珠宝、腕表、高端产品","镜头越慢音乐越显贵"),
    ("时尚走秀","fashion runway electronic chic","120-128","电子+贝斯","服装、美妆、时尚大片","步点与鼓点对齐"),
    ("建筑空间","architecture ambient minimal","70-90","氛围电子","地产、酒店、空间展示","长镜头推拉配长音"),
  ]),
  ("轻快商务",[
    ("商务励志","corporate upbeat business success","110-125","钢琴+电子鼓","企业介绍、团队展示","数据字幕出现时音乐别太满"),
    ("产品开箱","product unboxing plucky happy","105-125","拨弦+轻打击","开箱、测评、种草","产品亮相瞬间卡副歌"),
    ("电商促销","shopping sale energetic pop","120-135","流行电子","大促、直播预热","价格字幕弹出对齐重音"),
  ]),
  ("信任稳重",[
    ("金融稳重","finance corporate trustworthy piano","80-100","钢琴+低音弦乐","银行、保险、咨询","避免花哨音色，突出专业感"),
    ("医疗健康","medical healthcare calm piano","65-85","钢琴+氛围","医院、健康产品","音量柔和，忌紧张音色"),
    ("教育培训","education inspiring acoustic","90-110","吉他+钢琴","课程、校园、培训机构","学员笑脸段落配副歌"),
  ]),
 ]),
 ("旅行/风光","🌍","航拍风光、旅行大片、纪录片",[
  ("壮阔",[
    ("山川史诗","epic nature mountains cinematic","80-100","管弦+合唱","雪山、峡谷、大江大河","航拍拉升镜头配渐强"),
    ("海洋辽阔","ocean waves cinematic ambient","60-80","氛围+钢琴","海岛、海岸线","海浪声与音乐各占一半"),
    ("星空银河","space stars ambient cinematic","55-75","合成器氛围","星空、延时摄影","延时画面配长音最合适"),
  ]),
  ("治愈",[
    ("森林清晨","forest morning birds piano","60-80","钢琴+自然音","森林、溪流、田园","保留鸟鸣环境音"),
    ("田园牧歌","pastoral countryside folk","75-95","民谣+长笛","乡村、田野、牧场","适合慢节奏叙事"),
    ("雨后清新","rain calm piano healing","60-75","钢琴独奏","雨景、窗边、独处","雨声做底，钢琴做主"),
  ]),
  ("自由",[
    ("草原驰骋","grassland horse free folk","100-120","马头琴+打击乐","草原、骑行、奔跑","奔跑镜头踩鼓点"),
    ("海岛度假","tropical island ukulele vacation","95-115","尤克里里+钢鼓","海岛、沙滩、度假","适合明亮高饱和画面"),
    ("城市漫游","city walk jazz urban","90-110","爵士+贝斯","城市街头、夜景漫步","人流延时配爵士很出片"),
  ]),
 ]),
 ("美食","🍜","探店、烹饪、美食纪录片",[
  ("烟火气",[
    ("市井热闹","street food market lively chinese","100-120","民族打击+笛子","夜市、小吃街、菜市场","保留摊主吆喝原声做层次"),
    ("家常温暖","home cooking warm acoustic","80-100","吉他+钢琴","家常菜、家人吃饭","切菜声可做节奏点"),
    ("深夜食堂","late night food lofi jazz","70-90","爵士+Lo-fi","深夜小馆、独食","暖光画面配爵士绝配"),
  ]),
  ("高级餐厅",[
    ("法餐优雅","fine dining elegant jazz piano","75-95","爵士钢琴+贝斯","西餐、酒庄、品鉴","上菜镜头放慢，音乐留白"),
    ("日料匠心","japanese zen koto minimal","60-80","古筝/三味线感","日料、茶道、匠人","刀工特写配拨弦音"),
    ("烘焙甜蜜","bakery sweet piano cafe","85-105","钢琴+木琴","蛋糕、面包、甜品店","拉丝/切开瞬间卡点"),
  ]),
  ("欢快探店",[
    ("探店打卡","food vlog happy ukulele","105-125","尤克里里+拍手","探店、试吃、打卡","第一口表情配副歌进入"),
    ("辣味狂欢","spicy hot energetic funk","115-130","Funk+铜管","火锅、烧烤、重口味","红油翻滚镜头配铜管重音"),
    ("清爽夏日饮品","fresh summer drink pop","110-125","流行电子","奶茶、冰饮、水果","冰块声可做音效层"),
  ]),
 ]),
 ("运动/健身","🏃","健身、赛事、极限运动",[
  ("热血",[
    ("健身房燃脂","workout gym energetic edm","128-140","EDM+重鼓","撸铁、有氧、团课","动作组数与乐句对齐"),
    ("赛场冲刺","sports competition epic drums","130-150","管弦+重鼓","比赛、冲刺、夺冠","冲线瞬间音乐到最高潮"),
    ("拳击格斗","boxing fight aggressive trap","140-160","Trap+低音","格斗、拳击、力量训练","出拳动作踩重音"),
  ]),
  ("极限",[
    ("滑板街头","skateboard punk energetic","150-170","朋克摇滚","滑板、BMX、街头运动","摔倒保留原声更真实"),
    ("冲浪海浪","surfing summer rock waves","120-140","冲浪摇滚","冲浪、海上运动","浪尖镜头配吉他 solo"),
    ("滑雪速度","skiing fast electronic snow","128-145","电子+合成器","滑雪、速降","风声与音乐混合"),
  ]),
  ("节奏训练",[
    ("跑步节拍","running tempo beat 180bpm","170-180","电子节拍","跑步、马拉松","选与步频接近的 BPM"),
    ("瑜伽冥想","yoga meditation calm ambient","50-65","氛围+颂钵感","瑜伽、拉伸、冥想","呼吸节奏与乐句同步"),
    ("舞蹈律动","dance groove funk rhythm","110-125","Funk+贝斯","舞蹈、街舞、编舞","编舞动作天然踩点"),
  ]),
 ]),
 ("情感/剧情","🎭","微电影、情感短片、故事叙事",[
  ("伤感",[
    ("离别钢琴","sad farewell piano emotional","55-70","钢琴独奏","离别、车站、背影","哭戏处音乐退后，留原声"),
    ("遗憾弦乐","regret strings melancholy","60-75","大提琴+钢琴","回忆、错过、遗憾","闪回画面配弦乐长音"),
    ("雨夜独白","rainy night sad ambient","55-70","氛围+钢琴","独白、夜景、孤独","雨声与音乐融合"),
  ]),
  ("温暖回忆",[
    ("童年时光","childhood memories music box","65-85","音乐盒+钢琴","童年、老照片、故乡","音乐盒音色自带回忆感"),
    ("亲情守护","family love warm strings","65-85","弦乐+钢琴","父母、家人、团圆","拥抱镜头配副歌"),
    ("友情岁月","friendship acoustic warm","85-105","吉他+口琴","朋友、毕业、青春","合影定格配结尾乐句"),
  ]),
  ("紧张悬疑",[
    ("悬疑推进","suspense thriller tension strings","90-110","弦乐震音+低音","悬疑、推理、追踪","真相揭晓前留静默"),
    ("恐怖氛围","horror dark ambient scary","50-70","暗黑氛围+音效","恐怖、惊悚片段","跳吓点前音乐渐弱"),
    ("对峙压迫","confrontation dramatic drums","100-120","低音鼓+弦乐","对峙、谈判、冲突","台词交锋处压低音量"),
  ]),
  ("希望",[
    ("逆境重生","hope rebirth inspiring piano","70-90","钢琴渐强+弦乐","励志、康复、重生","从弱到强对应人物转变"),
    ("黎明曙光","dawn hope ambient sunrise","60-80","氛围+钢琴","日出、新生、出发","日出镜头配音乐打开"),
    ("梦想启程","dream journey uplifting folk","90-110","民谣+弦乐","逐梦、远行、毕业","行李/车站镜头配副歌"),
  ]),
 ]),
 ("儿童/家庭","🧸","亲子、儿童活动、家庭记录",[
  ("可爱",[
    ("萌娃日常","cute baby happy xylophone","100-120","木琴+拨弦","宝宝日常、萌宠","笑声原声比音乐更重要"),
    ("童话世界","fairy tale magic harp","75-95","竖琴+长笛","童话装扮、绘本故事","星光特效配竖琴滑音"),
    ("游乐园","amusement park cheerful circus","115-135","马戏团风管乐","游乐园、生日派对","旋转木马镜头配圆舞曲感"),
  ]),
  ("温馨",[
    ("亲子时光","family warm piano children","70-90","钢琴+吉他","亲子互动、成长记录","成长蒙太奇配副歌"),
    ("晚安摇篮","lullaby sleep baby calm","50-65","音乐盒+钢琴","睡前、婴儿、安抚","音量轻柔，避免突然强音"),
    ("节日团圆","family reunion festive warm","90-110","民族乐器+钢琴","春节、团圆饭","举杯镜头卡点"),
  ]),
 ]),
 ("节日/活动","🎉","年会、颁奖、节日庆典",[
  ("喜庆中国风",[
    ("春节喜庆","chinese new year festive traditional","110-130","唢呐+锣鼓","春节拜年、庙会","拜年口号处音乐短暂停顿"),
    ("国潮电子","chinese style electronic guochao","120-135","民乐采样+电子","国潮品牌、汉服活动","汉服转身卡鼓点"),
    ("古风江湖","ancient chinese guzheng flute","75-95","古筝+竹笛","古风、汉服、武侠","剑舞/舞蹈配笛子乐句"),
  ]),
  ("颁奖年会",[
    ("颁奖典礼","award ceremony grand orchestra","95-115","管弦+铜管","颁奖、上台领奖","获奖者上台步伐配乐句"),
    ("年会开场","annual party opening energetic","125-140","电子+铜管","年会开场、倒计时","倒计时数字与鼓点同步"),
    ("抽奖紧张","lottery suspense drum roll","100-120","鼓点渐强","抽奖环节","开奖瞬间停鼓+欢呼"),
  ]),
  ("生日派对",[
    ("生日快乐","birthday party happy celebration","110-130","流行+拍手","生日、派对、惊喜","吹蜡烛前音乐渐弱"),
    ("圣诞温馨","christmas warm bells piano","80-100","铃铛+钢琴","圣诞、冬日活动","雪花特效配铃铛音"),
    ("万圣节搞怪","halloween spooky fun music","100-120","管风琴+搞怪音效","万圣节、装扮派对","惊吓点配音效更有效"),
  ]),
 ]),
 ("纪录片/知识","📚","纪录片、科普、课程讲解",[
  ("沉稳旁白",[
    ("旁白底乐","documentary background calm piano","60-80","钢琴+氛围垫音","旁白解说、访谈背景","旁白时音量压到 15%-25%"),
    ("历史厚重","history documentary epic strings","65-85","低音弦乐+合唱垫","历史、文物、古迹","文物特写配长音"),
    ("科学探索","science discovery curious ambient","75-95","电子氛围+钢琴","科普、实验、宇宙","实验成功瞬间音乐打开"),
  ]),
  ("好奇探索",[
    ("自然奇观","nature wonder cinematic curious","70-90","管弦+木管","自然、动物、奇观","动物出现配木管乐句"),
    ("城市观察","urban documentary jazz observation","85-105","爵士+贝斯","城市纪录片、市井观察","保留市井原声做底"),
    ("人物传记","biography emotional piano story","60-80","钢琴+大提琴","人物故事、传记片","人生转折点换乐段"),
  ]),
 ]),
 ("游戏/动漫","🎮","游戏视频、动漫剪辑、二次元",[
  ("热血战斗",[
    ("Boss 战","boss battle epic game orchestra","140-160","管弦+合唱+重鼓","Boss 战、团战高光","大招释放卡重音"),
    ("电竞高光","esports highlight energetic edm","130-150","EDM+Trap","击杀集锦、操作秀","击杀瞬间踩鼓点"),
    ("武侠江湖","wuxia chinese martial arts music","100-125","笛子+琵琶+鼓","武侠游戏、古风剪辑","招式连段配鼓点"),
  ]),
  ("清新二次元",[
    ("校园日常","anime school slice of life piano","85-105","钢琴+吉他","校园、日常、治愈番","适合 AMV 慢剪"),
    ("像素复古","chiptune retro 8bit game","120-140","8-bit 电子","复古游戏、像素风","转场用游戏音效"),
    ("冒险出发","adventure rpg journey orchestra","95-115","管弦+木管","RPG、冒险、探索","地图展开配主题旋律"),
  ]),
  ("紧张氛围",[
    ("潜行紧张","stealth tension ambient game","70-90","氛围+心跳鼓","潜行、恐怖游戏","被发现瞬间音乐突变"),
    ("末日废土","post apocalyptic dark ambient","55-75","暗黑氛围+吉他","末日、废土、生存","风声环境音叠加"),
    ("赛博朋克","cyberpunk synthwave neon","110-128","Synthwave 合成器","赛博朋克、霓虹夜景","霓虹闪烁与节拍同步"),
  ]),
 ]),
]

entries=[]
for use,icon,desc,moods in DATA:
    for mood,styles in moods:
        for name,en,bpm,inst,scene,tip in styles:
            entries.append(dict(use=use,icon=icon,mood=mood,name=name,en=en,
                                bpm=bpm,inst=inst,scene=scene,tip=tip))
uses=[dict(name=u,icon=i,desc=d,moods=[m for m,_ in moods]) for u,i,d,moods in DATA]

html = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>剪辑音频挑选工具 - 按用途/情绪/风格找 BGM</title>
<meta name="description" content="视频剪辑音频挑选工具：宣传片、婚礼、快剪、企业、旅行、美食等用途，震撼、温柔、热血等情绪，一级一级细化筛选，附英文搜索词直达免费可商用曲库。">
<style>
:root{--bg:#f6f7f9;--card:#fff;--text:#1a1d21;--muted:#6b7280;--accent:#7c3aed;--accent2:#2563eb;--border:#e5e7eb;--soft:#f1eafd;--radius:14px}
@media(prefers-color-scheme:dark){:root{--bg:#111418;--card:#1b1f24;--text:#e8eaed;--muted:#9aa3ad;--border:#2c3238;--soft:#2a2140}}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--text);line-height:1.6}
header{background:linear-gradient(135deg,#7c3aed,#db2777);color:#fff;padding:36px 20px 28px;text-align:center}
header h1{font-size:27px;margin-bottom:8px}header p{opacity:.92;font-size:15px}
header a{color:#fff}
.wrap{max-width:980px;margin:0 auto;padding:18px 14px 44px}
.searchbar{display:flex;gap:8px;margin-bottom:14px}
.searchbar input{flex:1;padding:13px 16px;font-size:16px;border:1px solid var(--border);border-radius:12px;background:var(--card);color:var(--text);outline:none}
.searchbar input:focus{border-color:var(--accent)}
.searchbar button{padding:0 18px;border:none;border-radius:12px;background:var(--accent);color:#fff;font-size:15px;cursor:pointer}
.level{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:16px;margin-bottom:14px}
.level h3{font-size:15px;margin-bottom:10px}.level h3 span{color:var(--muted);font-weight:400;font-size:13px}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{padding:8px 14px;border:1px solid var(--border);border-radius:999px;background:var(--bg);color:var(--text);font-size:14px;cursor:pointer}
.chip:hover{border-color:var(--accent)}
.chip.on{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
.chip small{opacity:.75}
.crumb{font-size:14px;color:var(--muted);margin:4px 2px 14px}
.crumb b{color:var(--accent)}
.toolbar{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px}
.toolbar .count{color:var(--muted);font-size:14px}
.toolbar button{padding:8px 14px;border:1px solid var(--border);border-radius:999px;background:var(--card);color:var(--text);cursor:pointer;font-size:14px}
.grid{display:grid;grid-template-columns:1fr;gap:14px}
@media(min-width:720px){.grid{grid-template-columns:1fr 1fr}}
.card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:18px}
.card .path{font-size:12px;color:var(--accent);font-weight:600;letter-spacing:.02em}
.card h4{font-size:18px;margin:4px 0 8px}
.meta{font-size:13px;color:var(--muted);display:grid;gap:2px;margin-bottom:10px}
.kw{background:var(--soft);border-radius:10px;padding:9px 12px;font-size:13px;word-break:break-word;margin-bottom:12px}
.kw code{font-family:ui-monospace,Menlo,monospace}
.actions{display:flex;gap:8px;flex-wrap:wrap}
.actions a,.actions button{flex:1;text-align:center;padding:10px 8px;border-radius:10px;font-size:14px;text-decoration:none;cursor:pointer;border:1px solid var(--border);background:var(--bg);color:var(--text);min-width:96px}
.actions a.main{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600}
.actions a.alt{background:var(--accent2);border-color:var(--accent2);color:#fff}
.empty{text-align:center;color:var(--muted);padding:44px 0}
.sources{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:18px;margin-top:20px;font-size:14px}
.sources h3{margin-bottom:8px}.sources li{margin:6px 0 6px 18px}
footer{text-align:center;color:var(--muted);font-size:13px;padding:10px 16px 36px}
.toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%);background:#111;color:#fff;padding:10px 20px;border-radius:999px;font-size:14px;display:none;z-index:50}

.tip-btn{margin-top:14px;background:#fff;color:#7c3aed;border:none;padding:8px 20px;border-radius:999px;font-size:14px;font-weight:700;cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.18)}
.tip-modal{display:none;position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:99;align-items:center;justify-content:center;padding:20px}
.tip-modal.open{display:flex}
.tip-box{background:#fff;color:#1a1d21;border-radius:18px;padding:24px 22px;max-width:340px;width:100%;text-align:center;position:relative}
.tip-box p{font-size:14px;color:#6b7280}
.tip-box img{max-width:260px;width:100%;border-radius:12px;margin:14px auto 8px;display:block}
.tip-close{position:absolute;top:10px;right:14px;background:none;border:none;font-size:22px;cursor:pointer;color:#9aa3ad}
.ad-slot{border:1.5px dashed var(--border);border-radius:14px;padding:18px;text-align:center;color:var(--muted);font-size:13px;margin:14px 0}

/* ===== Premium visual upgrade (shared across pages) ===== */
:root{
  --bg:#f5f5f4; --card:#ffffff; --text:#1c1917; --muted:#78716c;
  --accent:#1e40af; --accent-dark:#172f7d; --accent2:#334155;
  --border:#e7e5e4; --result-bg:#eef2ff; --soft:#eef2ff; --radius:18px;
  --shadow-sm:0 1px 2px rgba(28,25,23,.05),0 1px 3px rgba(28,25,23,.04);
  --shadow-md:0 2px 4px rgba(28,25,23,.05),0 16px 36px -16px rgba(28,25,23,.16);
  --shadow-lg:0 24px 56px -20px rgba(15,23,42,.35);
  --gold:#c9a45c; --nav-bg:rgba(255,255,255,.78);
}
@media (prefers-color-scheme: dark){
  :root{ --bg:#0b0c0f; --card:#14161b; --text:#eceef1; --muted:#9aa1ad;
    --accent:#8fb0ff; --accent-dark:#a9c2ff; --accent2:#94a3b8;
    --border:rgba(255,255,255,.09); --result-bg:#121a2e; --soft:#171d2e;
    --shadow-sm:0 1px 2px rgba(0,0,0,.4);
    --shadow-md:0 2px 4px rgba(0,0,0,.35),0 18px 38px -18px rgba(0,0,0,.65);
    --shadow-lg:0 28px 60px -22px rgba(0,0,0,.8);
    --nav-bg:rgba(16,18,23,.78); }
}
html{scroll-behavior:smooth}
body{font-family:-apple-system,BlinkMacSystemFont,"SF Pro Text","PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif;
  -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;letter-spacing:.01em}
::selection{background:rgba(30,64,175,.18)}

/* Header: deep ink with soft ambient glow, no candy gradient */
header{background:
  radial-gradient(720px 340px at 18% -10%,rgba(99,102,241,.38),transparent 62%),
  radial-gradient(640px 320px at 86% 0%,rgba(201,164,92,.20),transparent 60%),
  linear-gradient(165deg,#0b1220 0%,#131c30 52%,#1b2440 100%);
  color:#f5f6f8;padding:52px 20px 40px}
header h1{font-weight:750;letter-spacing:-.02em;line-height:1.2}
header p{color:rgba(238,241,247,.72);font-size:14.5px;letter-spacing:.02em}
header.hero{padding:36px 16px 26px}
header.hero h1{font-size:34px}
.cat-tip{color:rgba(238,241,247,.66)!important;font-size:13.5px;letter-spacing:.06em}

/* Glass category buttons */
.cat-btn{background:rgba(255,255,255,.07);color:#f5f6f8;border:1px solid rgba(255,255,255,.14);
  border-radius:18px;box-shadow:inset 0 1px 0 rgba(255,255,255,.09),0 14px 30px -16px rgba(0,0,0,.55);
  backdrop-filter:blur(14px) saturate(1.3);-webkit-backdrop-filter:blur(14px) saturate(1.3);
  transition:transform .22s ease,background .22s ease,border-color .22s ease}
.cat-btn small{color:rgba(238,241,247,.58)}
.cat-btn:hover{background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.30);transform:translateY(-2px)}
.cat-btn:active{transform:translateY(0) scale(.99)}
.cat-btn.active{outline:none;border-color:var(--gold);box-shadow:0 0 0 1px var(--gold),0 16px 32px -16px rgba(0,0,0,.6)}
.sub-panel{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);border-radius:18px;
  backdrop-filter:blur(14px) saturate(1.3);-webkit-backdrop-filter:blur(14px) saturate(1.3)}
.sub-panel .sub-tip{color:rgba(238,241,247,.78)}
.sub-btn{background:rgba(255,255,255,.94);color:#17233f;box-shadow:0 8px 20px -10px rgba(0,0,0,.5);
  transition:transform .18s ease,background .18s ease}
.sub-btn:hover{background:#fff;transform:translateY(-1px)}
.sub-btn.active{background:var(--gold);color:#1c1917}
.scroll-hint{color:rgba(238,241,247,.55);letter-spacing:.14em;font-size:12px}

/* Tip / share buttons */
.tip-btn{background:rgba(255,255,255,.96);color:#17233f;padding:9px 22px;font-weight:650;
  box-shadow:0 10px 24px -12px rgba(0,0,0,.55);transition:transform .18s ease,box-shadow .18s ease}
.tip-btn:hover{transform:translateY(-1px);box-shadow:0 14px 28px -12px rgba(0,0,0,.6)}
.share-btn{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.28);color:#f5f6f8;
  backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);font-weight:650;transition:background .18s ease,transform .18s ease}
.share-btn:hover{background:rgba(255,255,255,.16);transform:translateY(-1px)}

/* Sticky nav: frosted glass */
nav{background:var(--nav-bg);backdrop-filter:blur(16px) saturate(1.5);-webkit-backdrop-filter:blur(16px) saturate(1.5);
  border-bottom:1px solid var(--border);padding:10px 12px;scrollbar-width:none}
nav::-webkit-scrollbar{display:none}
nav a{font-size:13.5px;color:var(--muted);transition:color .18s ease,background .18s ease}
nav a:hover{background:var(--result-bg);color:var(--accent)}

/* Cards & sections */
section,.level,.card,.sources,.privacy{border-radius:var(--radius);box-shadow:var(--shadow-sm)}
section{padding:26px 24px}
section h2{font-size:19px;font-weight:700;letter-spacing:-.01em}
section .desc{line-height:1.65}
.card{transition:transform .22s ease,box-shadow .22s ease,border-color .22s ease}
.card:hover{transform:translateY(-2px);box-shadow:var(--shadow-md)}
.card h4{letter-spacing:-.01em}
.card .path{color:var(--gold);letter-spacing:.08em;text-transform:none}
.level h3{font-weight:650;letter-spacing:.01em}
main{gap:18px}

/* Inputs */
input,select,.searchbar input{background:var(--card);border-radius:12px;transition:border-color .18s ease,box-shadow .18s ease}
input:focus,select:focus,.searchbar input:focus{border-color:var(--accent);
  box-shadow:0 0 0 3.5px var(--result-bg)}
label{font-size:13.5px;color:var(--muted);font-weight:550}

/* Primary buttons */
button{background:linear-gradient(180deg,#24479f,#1e40af);border-radius:12px;font-weight:650;letter-spacing:.02em;
  box-shadow:0 12px 24px -12px rgba(30,64,175,.55);transition:transform .16s ease,box-shadow .16s ease,filter .16s ease}
button:hover{background:linear-gradient(180deg,#24479f,#1e40af);filter:brightness(1.08);transform:translateY(-1px)}
button:active{transform:scale(.99)}
@media (prefers-color-scheme: dark){
  button{background:linear-gradient(180deg,#3d5fb8,#2c4a9e);color:#fff;box-shadow:0 12px 26px -12px rgba(61,95,184,.6)}
  button:hover{background:linear-gradient(180deg,#3d5fb8,#2c4a9e)}
}
.cat-btn,.sub-btn,.tip-btn,.share-btn,.chip,.toolbar button,.actions a,.actions button{box-shadow:none}
.cat-btn{box-shadow:inset 0 1px 0 rgba(255,255,255,.09),0 14px 30px -16px rgba(0,0,0,.55)}
.sub-btn{box-shadow:0 8px 20px -10px rgba(0,0,0,.5)}
.tip-btn{box-shadow:0 10px 24px -12px rgba(0,0,0,.55)}

/* Results & status */
.result{border:1px solid var(--border);border-radius:14px;padding:16px 18px}
.result .big{letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.status{border:1px solid var(--border);border-radius:14px}
.kw{border:1px solid var(--border);border-radius:12px}
.privacy{line-height:1.7}

/* Chips */
.chip{transition:border-color .16s ease,background .16s ease,color .16s ease,transform .16s ease}
.chip:hover{transform:translateY(-1px)}
.chip.on{background:#17233f;border-color:#17233f;color:#fff}
@media (prefers-color-scheme: dark){.chip.on{background:#e8ecf4;border-color:#e8ecf4;color:#14161b}}
.toolbar button{transition:border-color .16s ease,transform .16s ease}
.toolbar button:hover{transform:translateY(-1px)}
.actions a,.actions button{border-radius:12px;transition:transform .16s ease,filter .16s ease}
.actions a:hover,.actions button:hover{transform:translateY(-1px);filter:brightness(1.04)}
.actions a.main{background:linear-gradient(180deg,#24479f,#1e40af);border-color:transparent}
.actions a.alt{background:linear-gradient(180deg,#3b4a63,#2b3850);border-color:transparent;color:#fff}
.searchbar button{border-radius:12px;padding:0 20px}

/* Ad screen: formal media-kit feel */
.ad-screen{background:
  radial-gradient(680px 360px at 50% 8%,var(--result-bg),transparent 65%),var(--bg)}
.ad-inner h2{font-size:24px;font-weight:720;letter-spacing:.04em}
.ad-inner p{letter-spacing:.02em}
.ad-slot,.ad-slot-big{border:1px dashed var(--border);border:1px dashed color-mix(in srgb,var(--muted) 45%,transparent);border-radius:20px;
  background:
    radial-gradient(circle at 1px 1px,color-mix(in srgb,var(--muted) 16%,transparent) 1px,transparent 0) 0 0/22px 22px,
    var(--card);
  box-shadow:var(--shadow-sm)}
.ad-slot-big .ad-word{font-size:34px;font-weight:700;letter-spacing:.5em;text-indent:.5em;color:var(--muted);opacity:.75}
.ad-slot-big .ad-sub{letter-spacing:.08em;font-size:13px}
.ad-screen .scroll-hint{color:var(--muted)}

/* Tip modal */
.tip-modal{background:rgba(9,11,16,.55);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
.tip-box{border-radius:24px;padding:28px 24px;box-shadow:var(--shadow-lg)}
.tip-box img{border-radius:16px}
.toast{background:rgba(20,22,27,.92);backdrop-filter:blur(8px);box-shadow:var(--shadow-md)}
footer{letter-spacing:.03em;font-size:12.5px}
#img-preview{border-radius:14px;box-shadow:var(--shadow-sm)}
input[type=color]{border-radius:12px}
input[type=range]{accent-color:var(--accent)}

@media(max-width:480px){
  header{padding:42px 18px 34px}
  header.hero{padding:30px 14px 22px}
  header.hero h1{font-size:29px}
  section{padding:22px 18px}
  .cat-btn{padding:15px 13px;border-radius:16px}
  .ad-slot-big .ad-word{font-size:26px}
}
@media (prefers-reduced-motion: reduce){
  html{scroll-behavior:auto}
  .scroll-hint{animation:none}
  *{transition:none!important}
}

/* ===== v2 二级页与一级页统一 + 打赏弹窗排版修复 ===== */
html{scroll-behavior:smooth}
section[id],.level[id]{scroll-margin-top:76px}
/* 打赏弹窗：标题居中、关闭按钮同行对齐 */
.tip-box{padding:20px 22px 24px;max-width:360px}
.tip-head{display:grid;grid-template-columns:38px 1fr 38px;align-items:center;gap:8px;margin-bottom:8px}
.tip-head h3{margin:0;font-size:18px;font-weight:720;letter-spacing:.01em;line-height:1.35;text-align:center}
.tip-head-spacer{width:38px;height:38px}
.tip-close{position:static;width:38px;height:38px;border-radius:50%;background:rgba(15,23,42,.06);border:1px solid rgba(15,23,42,.08);font-size:20px;line-height:1;display:flex;align-items:center;justify-content:center;color:#64748b;padding:0;box-shadow:none;cursor:pointer;transition:background .16s ease,color .16s ease,transform .16s ease}
.tip-close:hover{background:rgba(15,23,42,.12);color:#0f172a;transform:rotate(90deg)}
.tip-box p{line-height:1.65}
.tip-box img{margin:16px auto 10px}
@media(max-width:480px){.tip-box{padding:16px 16px 20px}.tip-head{grid-template-columns:36px 1fr 36px}.tip-close,.tip-head-spacer{width:36px;height:36px}.tip-head h3{font-size:17px}}

/* 二级工具页：沿用一级页深墨+毛玻璃+香槟金 */
.tool-topbar{position:sticky;top:0;z-index:60;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 16px;background:rgba(11,18,32,.88);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid rgba(255,255,255,.09)}
.back-btn{display:inline-flex;align-items:center;gap:6px;min-height:42px;padding:9px 16px;border-radius:999px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);color:#fff;text-decoration:none;font-size:15px;font-weight:650;letter-spacing:.02em;box-shadow:inset 0 1px 0 rgba(255,255,255,.12);transition:background .16s ease,transform .16s ease}
.back-btn:hover{background:rgba(255,255,255,.18);transform:translateX(-2px)}
.topbar-actions{display:flex;gap:8px}
.topbar-actions .tip-btn{min-height:42px;padding:9px 14px;border-radius:999px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.22);color:#fff;font-size:14px;box-shadow:none}
.topbar-actions .tip-btn:hover{background:rgba(255,255,255,.18)}
header.tool-hero{position:relative;overflow:hidden;background:radial-gradient(620px 300px at 18% -10%,rgba(99,102,241,.38),transparent 62%),radial-gradient(520px 280px at 88% 0%,rgba(201,164,92,.26),transparent 60%),linear-gradient(160deg,#0b1220,#1b2440);color:#fff;text-align:left;padding:34px 20px 30px}
header.tool-hero .hero-inner{max-width:960px;margin:0 auto}
header.tool-hero h1{font-size:30px;font-weight:750;letter-spacing:-.01em;line-height:1.25;margin:0 0 8px}
header.tool-hero p{color:rgba(255,255,255,.78);font-size:15px;line-height:1.7;margin:0;max-width:720px}
header.tool-hero p a{color:#e7cf9a}
.wrap,main{max-width:960px;margin:0 auto;padding:20px 16px 8px}
.level,section{background:var(--card);border:1px solid var(--border);border-radius:20px;box-shadow:var(--shadow-sm);padding:22px;margin:0 0 16px}
.level h3,section h2{font-size:18px;font-weight:720;letter-spacing:.01em;margin:0 0 14px}
.level h3 span{color:var(--muted);font-weight:500;font-size:13.5px;margin-left:6px}
.searchbar{display:flex;gap:10px;margin:0 0 16px}
.searchbar input{flex:1;min-height:50px;border-radius:14px;border:1px solid var(--border);background:var(--card);color:var(--text);padding:0 16px;font-size:15px;box-shadow:var(--shadow-sm);outline:none}
.searchbar input:focus{border-color:#c9a45c;box-shadow:0 0 0 4px rgba(201,164,92,.18)}
.chips{display:flex;flex-wrap:wrap;gap:9px}
.chip{min-height:42px;padding:9px 16px;border-radius:999px}
.grid{gap:14px}
.card,.plan-card{border-radius:18px}
.privacy{border-radius:18px;padding:18px 20px;margin:0 0 16px}
.tool-tabs{position:sticky;top:63px;z-index:55;display:flex;gap:8px;overflow-x:auto;padding:12px 2px;margin:0 0 6px;background:transparent;scrollbar-width:none}
.tool-tabs::-webkit-scrollbar{display:none}
.tool-tab{flex:0 0 auto;min-height:44px;padding:10px 17px;border-radius:999px;background:var(--card);border:1px solid var(--border);color:var(--text);font-size:15px;font-weight:620;box-shadow:var(--shadow-sm);cursor:pointer;transition:transform .16s ease,border-color .16s ease,background .16s ease}
.tool-tab:hover{transform:translateY(-1px)}
.tool-tab.on{background:#17233f;border-color:#c9a45c;color:#fff}
@media(prefers-color-scheme:dark){.tool-tab.on{background:#e8ecf4;color:#14161b}}
.wm-tool{display:none}
.wm-tool.show{display:block;animation:toolIn .22s ease}
@keyframes toolIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
@media(max-width:480px){
  .tool-topbar{padding:9px 12px}
  .back-btn{padding:9px 13px;font-size:14.5px}
  .topbar-actions .tip-btn{padding:9px 11px;font-size:13.5px}
  header.tool-hero{padding:26px 16px 24px}
  header.tool-hero h1{font-size:25px}
  .wrap,main{padding:16px 12px 4px}
  .level,section{padding:18px 16px;border-radius:18px}
  .tool-tabs{top:61px}
}
@media(prefers-reduced-motion:reduce){.wm-tool.show{animation:none}}


/* v2 audio polish */
.sources{background:var(--card);border:1px solid var(--border);border-radius:20px;box-shadow:var(--shadow-sm);padding:22px;margin:0 0 16px}
.sources h3{font-size:17px;font-weight:720;margin:0 0 10px}
.toolbar{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin:0 0 14px}
.crumb{color:var(--muted);font-size:14px;margin:0 0 12px}
.card{border:1px solid var(--border);box-shadow:var(--shadow-sm);transition:transform .16s ease,box-shadow .16s ease}
.card:hover{transform:translateY(-2px);box-shadow:var(--shadow-md)}
@media(max-width:480px){.sources{padding:18px 16px}}

/* ===== v3 按钮点击动画体系（全站统一） ===== */
:root{--fx-spring:cubic-bezier(.22,1.4,.36,1);--fx-ease:cubic-bezier(.22,1,.36,1)}
*{-webkit-tap-highlight-color:transparent}
button,a.cat-btn,.back-btn,nav a,.actions a{touch-action:manipulation;-webkit-tap-highlight-color:transparent;
  position:relative;overflow:hidden;user-select:none;-webkit-user-select:none;
  transition:transform .28s var(--fx-spring),background-color .25s var(--fx-ease),border-color .25s var(--fx-ease),
    color .25s var(--fx-ease),box-shadow .3s var(--fx-ease),filter .2s var(--fx-ease),opacity .2s var(--fx-ease)}
/* 按下瞬间：微缩 + 亮度微沉 + 阴影收缩，松手弹簧回弹 */
button:active:not(:disabled),a.cat-btn:active,.back-btn:active,.actions a:active{
  transform:scale(.965);filter:brightness(.97);transition-duration:.07s,.07s,.07s,.07s,.07s,.07s,.07s}
.cat-btn:active{transform:scale(.982)}
.chip:active,.sub-btn:active,.tool-tab:active,nav a:active{transform:scale(.94)}
.tip-close:active{transform:scale(.88) rotate(90deg)}
button:disabled{opacity:.55;cursor:not-allowed;transform:none!important;filter:none!important}
button:focus-visible,a:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
/* 桌面 hover：上浮 + 阴影加深（触屏不粘滞） */
@media(hover:hover) and (pointer:fine){
  button:hover:not(:disabled),a.cat-btn:hover,.back-btn:hover,.actions a:hover{transform:translateY(-2px)}
  .chip:hover,.sub-btn:hover,.tool-tab:hover,nav a:hover{transform:translateY(-1.5px)}
  .cat-btn:hover{box-shadow:inset 0 1px 0 rgba(255,255,255,.12),0 22px 40px -18px rgba(0,0,0,.65)}
  button:active:not(:disabled),a.cat-btn:active,.back-btn:active{transform:translateY(0) scale(.965)}
  .cat-btn:active{transform:translateY(0) scale(.982)}
  .chip:active,.sub-btn:active,.tool-tab:active,nav a:active{transform:translateY(0) scale(.94)}
}
/* 涟漪波纹（JS 事件委托注入，动态按钮同样生效） */
.fx-ripple{position:absolute;border-radius:50%;pointer-events:none;z-index:0;
  background:radial-gradient(circle,rgba(255,255,255,.5) 0%,rgba(201,164,92,.32) 45%,rgba(201,164,92,0) 72%);
  transform:translate(-50%,-50%) scale(0);animation:fx-ripple .62s var(--fx-ease) forwards}
@keyframes fx-ripple{to{transform:translate(-50%,-50%) scale(1);opacity:0}}
/* 选中态：平滑过渡 + 轻微弹跳 + 金色光晕 */
@keyframes fx-pop{0%{transform:scale(.94)}55%{transform:scale(1.045)}100%{transform:scale(1)}}
.cat-btn.active{box-shadow:0 0 0 1px var(--gold),0 0 22px -4px rgba(201,164,92,.55),0 16px 32px -16px rgba(0,0,0,.6)}
.sub-btn.active,.chip.on,.tool-tab.on{animation:fx-pop .34s var(--fx-spring);
  box-shadow:0 0 0 1px rgba(201,164,92,.65),0 10px 22px -10px rgba(201,164,92,.65)}
/* 分类细分面板：高度+透明度平滑展开/收起 */
.sub-panel{display:block;max-height:0;opacity:0;visibility:hidden;overflow:hidden;margin-top:0;
  transform:translateY(-6px);padding-top:0;padding-bottom:0;border-width:0;
  transition:max-height .42s var(--fx-ease),opacity .3s var(--fx-ease),transform .42s var(--fx-ease),
    margin-top .42s var(--fx-ease),padding .42s var(--fx-ease),visibility 0s linear .42s}
.sub-panel.open{max-height:420px;opacity:1;visibility:visible;margin-top:12px;transform:none;
  padding-top:14px;padding-bottom:14px;border-width:1px;
  transition:max-height .42s var(--fx-ease),opacity .32s var(--fx-ease) .05s,transform .42s var(--fx-ease),
    margin-top .42s var(--fx-ease),padding .42s var(--fx-ease),visibility 0s}
.sub-panel .sub-btn{opacity:0;transform:translateY(8px)}
.sub-panel.open .sub-btn{opacity:1;transform:none;transition:opacity .3s var(--fx-ease),transform .38s var(--fx-spring),background-color .25s,color .25s,box-shadow .3s}
.sub-panel.open .sub-btn:nth-child(2){transition-delay:.05s,.05s,0s,0s,0s}
.sub-panel.open .sub-btn:nth-child(3){transition-delay:.1s,.1s,0s,0s,0s}
.sub-panel.open .sub-btn:nth-child(4){transition-delay:.15s,.15s,0s,0s,0s}
.sub-panel.open .sub-btn:active{transform:scale(.94);transition-delay:0s}
@media(hover:hover) and (pointer:fine){.sub-panel.open .sub-btn:hover{transform:translateY(-1.5px);transition-delay:0s}
.sub-panel.open .sub-btn:active{transform:translateY(0) scale(.94)}}
/* 工具表单出现：淡入 + 轻微上移 */
@keyframes fx-in{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
section.tool.open{animation:fx-in .42s var(--fx-ease)}
.wm-tool.show{animation:fx-in .38s var(--fx-ease)}
.result,.status{animation:fx-in .36s var(--fx-ease)}
/* 打赏弹窗：遮罩淡入 + 卡片弹簧浮现，关闭同样平滑 */
.tip-modal{display:flex;opacity:0;visibility:hidden;transition:opacity .28s var(--fx-ease),visibility 0s linear .28s}
.tip-modal.open{opacity:1;visibility:visible;transition:opacity .28s var(--fx-ease),visibility 0s}
.tip-box{transform:translateY(18px) scale(.95);opacity:0;
  transition:transform .42s var(--fx-spring),opacity .3s var(--fx-ease)}
.tip-modal.open .tip-box{transform:none;opacity:1}
@media (prefers-reduced-motion: reduce){
  *,*::before,*::after{animation:none!important;transition:none!important}
  .sub-panel{transition:none!important}
  .fx-ripple{display:none!important}
}

</style>
</head>
<body>
<div class="tool-topbar">
  <a class="back-btn" href="index.html">← 返回工具箱</a>
  <div class="topbar-actions"><button class="tip-btn" onclick="openTip()">☕ 打赏作者</button><button class="tip-btn" onclick="shareSite()">📤 分享</button></div>
</div>
<header class="tool-hero"><div class="hero-inner">
  <h1>🎵 剪辑音频挑选工具</h1>
  <p>用途 → 情绪 → 风格，一级一级细化，帮你快速找到合适的 BGM。点哪个选哪个，下面直接出选曲方案。</p>
</div></header>
<div class="wrap">
  <div class="searchbar">
    <input id="q" type="search" placeholder="搜索：婚礼 温柔 钢琴 / 宣传片 震撼 / wedding piano…">
    <button onclick="clearAll()">重置</button>
  </div>

  <div class="level">
    <h3>第一级 · 用途 <span>你的视频是什么类型？</span></h3>
    <div class="chips" id="use-chips"></div>
  </div>
  <div class="level" id="mood-level" style="display:none">
    <h3>第二级 · 情绪 <span>想要什么感觉？</span></h3>
    <div class="chips" id="mood-chips"></div>
  </div>
  <div class="level" id="style-level" style="display:none">
    <h3>第三级 · 风格细化 <span>乐器 / 节奏 / 场景</span></h3>
    <div class="chips" id="style-chips"></div>
  </div>

  <div class="crumb" id="crumb"></div>
  <div class="toolbar">
    <span class="count" id="count"></span>
    <span>
      <button onclick="toggleFav()" id="fav-btn">☆ 只看收藏</button>
      <button onclick="randomPick()">🎲 随机来一首灵感</button>
    </span>
  </div>
  <div class="grid" id="grid"></div>
  <div class="empty" id="empty" style="display:none">没有匹配的音频方案，试试减少筛选条件或换个关键词。</div>

  <div class="sources">
    <h3>免费曲库说明</h3>
    <ul>
      <li><b>Pixabay Music</b>：免费可商用、无需署名，本工具的「去曲库找歌」直达对应搜索结果，试听后下载 MP3 即可。</li>
      <li><b>Mixkit / Uppbeat</b>：同样有免费可商用曲目，Uppbeat 免费版每月有下载数量限制。</li>
      <li>下载前请再确认曲目页的授权说明；标有 Content ID 的曲目用于变现视频时要格外留意。</li>
      <li>本工具提供的是选曲方案与搜索词，不直接托管音乐文件，避免版权问题。</li>
    </ul>
  </div>
</div>

<div class="ad-slot">广告位预留 · 接入广告联盟后在此展示</div>
<footer>剪辑音频挑选工具 · 共 <span id="total"></span> 个选曲方案 · 收藏保存在本机浏览器<br><a href="index.html#guestbook" style="color:var(--accent);text-decoration:none;font-weight:650">💬 去留言板</a></footer>
<div class="toast" id="toast"></div>

<script>
var USES = __USES__;
var ENTRIES = __ENTRIES__;
var sel = {use:'', mood:'', style:''};
var favOnly = false;
var favs = JSON.parse(localStorage.getItem('audio-favs')||'[]');

function $(id){return document.getElementById(id);}
function toast(msg){var t=$('toast');t.textContent=msg;t.style.display='block';setTimeout(function(){t.style.display='none';},1600);}
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;');}

function renderChips(){
  var uc=$('use-chips'); uc.innerHTML='';
  USES.forEach(function(u){
    var n=ENTRIES.filter(function(e){return e.use===u.name;}).length;
    var b=document.createElement('button');
    b.className='chip'+(sel.use===u.name?' on':'');
    b.innerHTML=u.icon+' '+esc(u.name)+' <small>'+n+'</small>';
    b.title=u.desc;
    b.onclick=function(){
      sel.use = sel.use===u.name ? '' : u.name;
      sel.mood=''; sel.style=''; render();
    };
    uc.appendChild(b);
  });
  var moods=[];
  if(sel.use){
    var u=USES.filter(function(x){return x.name===sel.use;})[0];
    moods=u?u.moods:[];
  }
  $('mood-level').style.display = sel.use ? '' : 'none';
  var mc=$('mood-chips'); mc.innerHTML='';
  moods.forEach(function(m){
    var b=document.createElement('button');
    b.className='chip'+(sel.mood===m?' on':'');
    b.textContent=m;
    b.onclick=function(){ sel.mood = sel.mood===m?'':m; sel.style=''; render(); };
    mc.appendChild(b);
  });
  var styles=[];
  if(sel.use&&sel.mood){
    styles=ENTRIES.filter(function(e){return e.use===sel.use&&e.mood===sel.mood;})
                  .map(function(e){return e.name;});
  }
  $('style-level').style.display = (sel.use&&sel.mood) ? '' : 'none';
  var sc=$('style-chips'); sc.innerHTML='';
  styles.forEach(function(s){
    var b=document.createElement('button');
    b.className='chip'+(sel.style===s?' on':'');
    b.textContent=s;
    b.onclick=function(){ sel.style = sel.style===s?'':s; render(); };
    sc.appendChild(b);
  });
}

function filtered(){
  var q=$('q').value.trim().toLowerCase();
  return ENTRIES.filter(function(e){
    if(sel.use&&e.use!==sel.use) return false;
    if(sel.mood&&e.mood!==sel.mood) return false;
    if(sel.style&&e.name!==sel.style) return false;
    if(favOnly&&favs.indexOf(e.use+'|'+e.mood+'|'+e.name)<0) return false;
    if(q){
      var hay=(e.use+' '+e.mood+' '+e.name+' '+e.en+' '+e.inst+' '+e.scene+' '+e.bpm).toLowerCase();
      var words=q.split(/\s+/);
      for(var i=0;i<words.length;i++) if(hay.indexOf(words[i])<0) return false;
    }
    return true;
  });
}

function pixabayUrl(en){return 'https://pixabay.com/music/search/'+encodeURIComponent(en)+'/';}
function mixkitUrl(en){return 'https://mixkit.co/free-stock-music/?q='+encodeURIComponent(en);}

function card(e){
  var key=e.use+'|'+e.mood+'|'+e.name;
  var fav=favs.indexOf(key)>=0;
  return '<div class="card">'+
    '<div class="path">'+e.icon+' '+esc(e.use)+' › '+esc(e.mood)+' › '+esc(e.name)+'</div>'+
    '<h4>'+esc(e.name)+'</h4>'+
    '<div class="meta">'+
      '<span>🎼 乐器：'+esc(e.inst)+'</span>'+
      '<span>🥁 节奏：'+esc(e.bpm)+' BPM</span>'+
      '<span>🎬 适用画面：'+esc(e.scene)+'</span>'+
      '<span>✂️ 剪辑建议：'+esc(e.tip)+'</span>'+
    '</div>'+
    '<div class="kw">搜索词：<code>'+esc(e.en)+'</code></div>'+
    '<div class="actions">'+
      '<a class="main" target="_blank" rel="noopener" href="'+pixabayUrl(e.en)+'">去 Pixabay 找歌</a>'+
      '<a class="alt" target="_blank" rel="noopener" href="'+mixkitUrl(e.en)+'">去 Mixkit 找歌</a>'+
      '<button onclick="copyKw(\''+e.en.replace(/'/g,"\\'")+'\')">复制搜索词</button>'+
      '<button onclick="toggleOneFav(\''+key.replace(/'/g,"\\'")+'\')">'+(fav?'★ 已收藏':'☆ 收藏')+'</button>'+
    '</div></div>';
}

function render(){
  renderChips();
  var path=[];
  if(sel.use)path.push(sel.use);
  if(sel.mood)path.push(sel.mood);
  if(sel.style)path.push(sel.style);
  $('crumb').innerHTML = path.length
    ? '当前路径：<b>'+path.map(esc).join(' › ')+'</b>（点已选标签可取消）'
    : '从上面选一个用途开始，一级一级细化；也可以直接搜索关键词。';
  var list=filtered();
  $('count').textContent='共 '+list.length+' 个选曲方案';
  $('grid').innerHTML=list.map(card).join('');
  $('empty').style.display=list.length?'none':'';
  $('fav-btn').textContent=favOnly?'★ 只看收藏':'☆ 只看收藏';
}

function copyKw(en){
  if(navigator.clipboard&&navigator.clipboard.writeText){
    navigator.clipboard.writeText(en).then(function(){toast('搜索词已复制：'+en);});
  }else{
    var ta=document.createElement('textarea');ta.value=en;document.body.appendChild(ta);
    ta.select();document.execCommand('copy');ta.remove();toast('搜索词已复制：'+en);
  }
}
function toggleOneFav(key){
  var i=favs.indexOf(key);
  if(i>=0)favs.splice(i,1);else favs.push(key);
  localStorage.setItem('audio-favs',JSON.stringify(favs));
  render();
}
function toggleFav(){favOnly=!favOnly;render();}
function randomPick(){
  var list=filtered();
  if(!list.length){toast('当前筛选下没有方案');return;}
  var e=list[Math.floor(Math.random()*list.length)];
  sel={use:e.use,mood:e.mood,style:e.name};
  $('q').value='';favOnly=false;render();
  window.scrollTo({top:0,behavior:'smooth'});
  toast('灵感来了：'+e.use+' · '+e.mood+' · '+e.name);
}
function clearAll(){sel={use:'',mood:'',style:''};favOnly=false;$('q').value='';render();}

$('q').addEventListener('input',render);
$('total').textContent=ENTRIES.length;
render();
</script>

<div class="tip-modal" id="tip-modal" onclick="if(event.target===this)closeTip()">
  <div class="tip-box">
    <div class="tip-head"><span class="tip-head-spacer"></span><h3>☕ 请作者喝杯咖啡</h3><button class="tip-close" onclick="closeTip()" aria-label="关闭">×</button></div>
    <p>工具全部免费使用，觉得好用欢迎打赏支持继续更新</p>
    <img src="alipay-qr.jpg" alt="支付宝打赏收款码">
    <p>打开支付宝扫一扫 · 金额随意，感谢支持 🙏</p>
  </div>
</div>
<script>
function openTip(){document.getElementById('tip-modal').classList.add('open');}
function closeTip(){document.getElementById('tip-modal').classList.remove('open');}
</script>

<script>
function shareSite(){
  var data={title:'剪辑音频挑选工具',text:'宣传片/婚礼/快剪 BGM 一级一级细化挑选，120个选曲方案直达免费曲库',url:location.href};
  if(navigator.share){navigator.share(data).catch(function(){});}
  else if(navigator.clipboard){navigator.clipboard.writeText(data.url).then(function(){toast('链接已复制，发给朋友吧');});}
  else{prompt('复制链接分享给朋友：',data.url);}
}
</script>
<script data-goatcounter="https://huarongchengshizhu.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>

<script>
/* v3 按钮涟漪：事件委托，动态生成的按钮（方案卡等）同样生效 */
(function(){
  if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  document.addEventListener('pointerdown',function(e){
    var el=e.target.closest?e.target.closest('button,a.cat-btn,.back-btn,nav a,.actions a'):null;
    if(!el||el.disabled)return;
    var r=el.getBoundingClientRect();
    if(!r.width||!r.height)return;
    var d=Math.max(r.width,r.height)*2.2;
    var s=document.createElement('span');
    s.className='fx-ripple';
    s.style.width=s.style.height=d+'px';
    s.style.left=((e.clientX||r.left+r.width/2)-r.left)+'px';
    s.style.top=((e.clientY||r.top+r.height/2)-r.top)+'px';
    el.appendChild(s);
    setTimeout(function(){if(s.parentNode)s.parentNode.removeChild(s);},680);
  },{passive:true});
})();
</script>
</body>
</html>
"""

html = html.replace("__USES__", json.dumps(uses, ensure_ascii=False))
html = html.replace("__ENTRIES__", json.dumps(entries, ensure_ascii=False))

# 内嵌支付宝打赏二维码（base64，避免二进制文件推送限制）
_qr = pathlib.Path(__file__).with_name("alipay-qr-small.jpg")
if _qr.exists():
    html = html.replace('src="alipay-qr.jpg"', 'src="data:image/jpeg;base64,' + base64.b64encode(_qr.read_bytes()).decode() + '"')
out = pathlib.Path(__file__).with_name("audio.html")
out.write_text(html, encoding="utf-8")
print(f"wrote {out} uses={len(uses)} entries={len(entries)} bytes={len(html.encode())}")
