// 界面文字：[英文, 日文]，键是中文原文。?lang=zh|en|ja 指定；没指定时，静态网页跟浏览器语言走，认不出就用英文，本机默认中文。
export const STATIC=document.documentElement.hasAttribute("data-static"),LANGS={en:"English",zh:"中文",ja:"日本語"};
const p=new URLSearchParams(location.search).get("lang"),auto=(navigator.languages||[navigator.language]).map(l=>l.slice(0,2)).find(l=>l in LANGS)||"en";
export const LANG=Object.hasOwn(LANGS,p)?p:STATIC?auto:"zh";
const M={
"大衣工作台":["Coat workshop","コート工房"],
"拖滑条或裁片上的圆点，衣服马上跟着变":["Drag a slider, or a dot on the pattern. The garment follows.","スライダーか型紙の丸い点をドラッグすると、服がすぐに変わります。"],
"连衣裙":["Dress","ワンピース"],"大衣":["Coats","コート"],
"从哪件开始":["Start from","ベース"],
"版型":["Fit","サイズ"],"裁片":["Pattern","型紙"],
"拖圆点改版型，虚线是原来的样子":["Drag a dot to change the pattern. Dashed: where you started.","丸い点をドラッグで型紙を変更。点線は元の形です。"],
"成衣尺寸（cm）":["Finished size (cm)","仕上がり寸法（cm）"],
"布料":["Cloth","生地"],"颜色":["Color","色"],"硬度":["Stiffness","硬さ"],"完成":["Finish","仕上げ"],
"恢复原样":["Start over","元に戻す"],"重新穿一遍":["Put it on again","着せ直す"],"复制链接":["Copy link","リンクをコピー"],"存成图片":["Save picture","画像を保存"],"代码":["Code on GitHub","GitHubのコード"],
"收腰大衣":["Fitted coat","ウエストシェイプ"],"大摆大衣":["Flared coat","フレアコート"],"直筒大衣":["Straight coat","ストレートコート"],"西服":["Suit jacket","ジャケット"],
"扣子":["Buttons","ボタン"],"单排":["Single-breasted","シングル"],"双排":["Double-breasted","ダブル"],"驳领":["Lapel","ラペル"],"平驳领":["Notch","ノッチ"],"戗驳领":["Peak","ピーク"],
"大小":["Body","身頃"],"公主线":["Princess line","プリンセスライン"],"袖子":["Sleeves","袖"],
"肩宽":["Shoulders","肩幅"],"胸围":["Chest","胸囲"],"侧缝收腰":["Side waist","脇の絞り"],"下摆围":["Hem","裾回り"],"衣长":["Length","着丈"],
"前片收腰":["Front waist","前の絞り"],"后片收腰":["Back waist","後の絞り"],"每条缝放摆":["Flare per seam","裾の広がり"],"前线离中线":["Front line","前線の位置"],"后线离中线":["Back line","後線の位置"],
"袖长":["Sleeve length","袖丈"],"袖口围":["Cuff","袖口"],"腰围":["Waist","ウエスト"],
"前中片":["Center front","前中心"],"后中片":["Center back","後中心"],"前侧片":["Side front","前脇"],"后侧片":["Side back","後脇"],"前片":["Front","前身頃"],"后片":["Back","後身頃"],"袖前片":["Front sleeve","前袖"],"袖后片":["Back sleeve","後袖"],
"链接复制好了":["Link copied. It opens this exact garment.","コピーしました。このコートがそのまま開きます。"],
"正在打开…":["Loading…","読み込み中…"],"打不开，请刷新再试":["Could not load. Please refresh the page.","読み込めませんでした。再読み込みしてください。"]};
export const T=s=>LANG=="zh"?s:M[s]?.[LANG=="ja"?1:0]??s;
document.documentElement.lang=LANG;document.title=T("大衣工作台");
if(LANG!="zh"){const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(w.nextNode()){const t=w.currentNode;if(!/SCRIPT|STYLE/.test(t.parentNode.nodeName)&&t.data.trim()&&!t.parentNode.closest("#lang"))t.data=T(t.data.trim())}}
