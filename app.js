const TYPES={
 "ロト7":{min:1,max:37,pick:7},"ロト6":{min:1,max:43,pick:6},"ミニロト":{min:1,max:31,pick:5},
 "ビンゴ5":{min:1,max:40,pick:8},"ナンバーズ3":{min:0,max:9,pick:3,digits:true},"ナンバーズ4":{min:0,max:9,pick:4,digits:true}
};
let draws=JSON.parse(localStorage.getItem("kl_draws")||"[]");
let shops=JSON.parse(localStorage.getItem("kl_shops")||"[]");
let predictions=[];
let freqChart=null,parityChart=null;
const $=id=>document.getElementById(id);
function csvParse(text){const lines=text.replace(/^\uFEFF/,"").trim().split(/\r?\n/);if(!lines.length)return[];const headers=splitCSV(lines.shift()).map(x=>x.trim());return lines.filter(Boolean).map(line=>{const vals=splitCSV(line);return Object.fromEntries(headers.map((h,i)=>[h,(vals[i]||"").trim()]));});}
function splitCSV(line){let out=[],v="",q=false;for(let i=0;i<line.length;i++){let c=line[i];if(c==='"'&&line[i+1]==='"'&&q){v+='"';i++;}else if(c==='"')q=!q;else if(c===","&&!q){out.push(v);v="";}else v+=c;}out.push(v);return out;}
function nums(s){return String(s||"").match(/\d+/g)?.map(Number)||[];}
function save(){localStorage.setItem("kl_draws",JSON.stringify(draws));localStorage.setItem("kl_shops",JSON.stringify(shops));updateCounts();}
function updateCounts(){$("drawCount").textContent=draws.length.toLocaleString();$("shopCount").textContent=shops.length.toLocaleString();}
function fillKinds(){["statsKind","predictKind","checkKind"].forEach(id=>$(id).innerHTML=Object.keys(TYPES).map(k=>`<option>${k}</option>`).join(""));}
function showPage(name){document.querySelectorAll(".page").forEach(p=>p.classList.toggle("active",p.id===name));document.querySelectorAll(".nav").forEach(b=>b.classList.toggle("active",b.dataset.page===name));if(name==="stats")renderStats();}
document.querySelectorAll(".nav").forEach(b=>b.addEventListener("click",()=>showPage(b.dataset.page)));
document.querySelectorAll("[data-go]").forEach(b=>b.addEventListener("click",()=>showPage(b.dataset.go)));
function selectedDraws(){let kind=$("statsKind").value,period=$("statsPeriod").value;let d=draws.filter(x=>x.lottery_type===kind);return period==="all"?d:d.slice(-Number(period));}
function renderStats(){let d=selectedDraws(),counts={};let odd=0,even=0;d.forEach(r=>nums(r.numbers).forEach(n=>{counts[n]=(counts[n]||0)+1;n%2?odd++:even++;}));let rows=Object.entries(counts).map(([number,count])=>({number:Number(number),count})).sort((a,b)=>b.count-a.count||a.number-b.number);
if(freqChart)freqChart.destroy();if(parityChart)parityChart.destroy();
if(window.Chart){freqChart=new Chart($("freqChart"),{type:"bar",data:{labels:rows.map(x=>x.number),datasets:[{label:"出現回数",data:rows.map(x=>x.count),backgroundColor:"#72e5b5",borderRadius:5}]},options:{responsive:true,plugins:{legend:{display:false}},scales:{x:{ticks:{color:"#a9bacb"},grid:{color:"#26364b"}},y:{beginAtZero:true,ticks:{color:"#a9bacb"},grid:{color:"#26364b"}}}}});
parityChart=new Chart($("parityChart"),{type:"doughnut",data:{labels:["奇数","偶数"],datasets:[{data:[odd,even],backgroundColor:["#72e5b5","#79b8ff"],borderColor:"#121d2d"}]},options:{plugins:{legend:{labels:{color:"#edf4fa"}}}}});}
$("frequencyTable").innerHTML=rows.length?`<table><thead><tr><th>順位</th><th>数字</th><th>出現回数</th></tr></thead><tbody>${rows.map((r,i)=>`<tr><td>${i+1}</td><td>${r.number}</td><td>${r.count}</td></tr>`).join("")}</tbody></table>`:"抽せん履歴CSVを読み込むと表示されます。";
}
$("statsKind").addEventListener("change",renderStats);$("statsPeriod").addEventListener("change",renderStats);
function makeOne(kind,weighted){let c=TYPES[kind],pool=Array.from({length:c.max-c.min+1},(_,i)=>i+c.min),freq={};if(weighted)draws.filter(d=>d.lottery_type===kind).forEach(d=>nums(d.numbers).forEach(n=>freq[n]=(freq[n]||0)+1));let out=[];while(out.length<c.pick){let n=pool[Math.floor(Math.random()*pool.length)];if(weighted){let total=pool.reduce((s,x)=>s+1+(freq[x]||0),0),r=Math.random()*total;n=pool.find(x=>(r-=1+(freq[x]||0))<0);}if(c.digits||!out.includes(n))out.push(n);}return c.digits?out:out.sort((a,b)=>a-b);}
$("generate").addEventListener("click",()=>{let kind=$("predictKind").value,count=Number($("ticketCount").value),weighted=$("predictMode").value==="weighted";predictions=[];let seen=new Set();while(predictions.length<count){let a=makeOne(kind,weighted),key=a.join("-");if(!seen.has(key)){seen.add(key);predictions.push(a);}}$("predictionResults").className="prediction-list";$("predictionResults").innerHTML=predictions.map((a,i)=>`<div class="prediction"><span class="num">${String(i+1).padStart(2,"0")}</span><div class="balls">${a.map(n=>`<span class="ball">${String(n).padStart(TYPES[kind].digits?1:2,"0")}</span>`).join("")}</div></div>`).join("");$("downloadPred").classList.remove("hidden");});
$("downloadPred").addEventListener("click",()=>downloadCSV("kokoro_predictions.csv",["ticket,numbers",...predictions.map((a,i)=>`${i+1},"${a.join(" ")}"`)].join("\n")));
$("compare").addEventListener("click",()=>{let p=nums($("yourNumbers").value),w=nums($("winningNumbers").value),hit=[...new Set(p.filter(x=>w.includes(x)))];$("checkResult").classList.remove("hidden");$("checkResult").innerHTML=`<b>一致した数字：${hit.length}個</b><p>${hit.length?hit.join(" ・ "):"一致した数字はありません"}</p>`;});
$("loadDraws").addEventListener("click",async()=>{let f=$("drawFile").files[0];if(!f){$("drawStatus").textContent="CSVファイルを選択してください。";return;}try{let rows=csvParse(await f.text());if(!rows.length||!rows[0].lottery_type||!rows[0].numbers)throw Error("列名 lottery_type と numbers が必要です");draws=rows;save();$("drawStatus").textContent=`${draws.length}件を読み込みました。`;renderStats();}catch(e){$("drawStatus").textContent="読み込みエラー："+e.message;}});
$("shopFile").addEventListener("change",async e=>{let f=e.target.files[0];if(!f)return;shops=csvParse(await f.text());save();renderShops();});
function renderShops(){let prefs=[...new Set(shops.map(s=>s.prefecture).filter(Boolean))].sort();$("prefFilter").innerHTML='<option value="">すべて</option>'+prefs.map(p=>`<option>${p}</option>`).join("");let q=$("shopSearch").value.toLowerCase(),pref=$("prefFilter").value;let rows=shops.filter(s=>(!pref||s.prefecture===pref)&&(!q||String(s.shop_name).toLowerCase().includes(q)));$("shopTable").innerHTML=rows.length?`<table><thead><tr>${["shop_name","prefecture","address","lottery_name","prize","draw_date","source_url"].map(x=>`<th>${x}</th>`).join("")}</tr></thead><tbody>${rows.map(r=>`<tr>${["shop_name","prefecture","address","lottery_name","prize","draw_date"].map(k=>`<td>${r[k]||""}</td>`).join("")}<td>${r.source_url?`<a href="${r.source_url}" target="_blank" rel="noopener">出典</a>`:""}</td></tr>`).join("")}</tbody></table>`:"該当する売り場データはありません。";}
$("prefFilter").addEventListener("change",renderShops);$("shopSearch").addEventListener("input",renderShops);
function downloadCSV(name,text){let a=document.createElement("a"),url=URL.createObjectURL(new Blob(["\uFEFF"+text],{type:"text/csv;charset=utf-8"}));a.href=url;a.download=name;a.click();URL.revokeObjectURL(url);}
$("downloadTemplate").addEventListener("click",()=>downloadCSV("draws_template.csv","lottery_type,draw_no,draw_date,numbers,bonus_numbers\nロト6,1,2000-10-05,3 11 18 26 34 41,7"));
$("clearData").addEventListener("click",()=>{if(confirm("このブラウザに保存された抽せん履歴・売り場データを削除しますか？")){draws=[];shops=[];save();$("drawStatus").textContent="保存データを削除しました。";renderStats();renderShops();}});
fillKinds();updateCounts();renderShops();
// KOKORO LOTTERY: 自動取得データの読み込み
async function loadProviderLotteryData() {
  const feeds = [
    ["ロト7", "loto7.json", 7, 37],
    ["ロト6", "loto6.json", 6, 43],
    ["ミニロト", "miniloto.json", 5, 31],
    ["ビンゴ5", "bingo5.json", 8, 40],
    ["ナンバーズ3", "numbers3.json", 3, 9],
    ["ナンバーズ4", "numbers4.json", 4, 9]
  ];

  const results = [];

  for (const [kind, file, count, max] of feeds) {
    try {
      const response = await fetch(
        `data/provider_raw/${file}`,
        { cache: "no-store" }
      );

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const records = await response.json();

      if (!Array.isArray(records)) {
        throw new Error("JSON形式が不正です");
      }

      let added = 0;

      for (const row of records) {
        const numbers = row.numbers;

        if (
          !Number.isInteger(Number(row.round)) ||
          !Array.isArray(numbers) ||
          numbers.length !== count ||
          !numbers.every(n =>
            Number.isInteger(n) && n >= 0 && n <= max
          )
        ) {
          continue;
        }

        if (
          !kind.startsWith("ナンバーズ") &&
          new Set(numbers).size !== numbers.length
        ) {
          continue;
        }

        const drawNo = Number(row.round);

        const exists = draws.some(d =>
          d.lottery_type === kind &&
          Number(d.draw_no) === drawNo
        );

        if (exists) continue;

        draws.push({
          lottery_type: kind,
          draw_no: drawNo,
          draw_date: row.date || "",
          numbers: numbers.join(" "),
          bonus_numbers: Array.isArray(row.bonus)
            ? row.bonus.join(" ")
            : "",
          source: "community"
        });

        added++;
      }

      results.push(`${kind}: ${added}件追加`);
    } catch (error) {
      results.push(`${kind}: 読込失敗 (${error.message})`);
    }
  }

  updateCounts();
  renderStats();

  if ($("drawStatus")) {
    $("drawStatus").textContent =
      "自動取得データの読み込み結果\n" + results.join("\n");
  }

  console.log("KOKORO LOTTERY データ読み込み:", results);
}

loadProviderLotteryData();
