// static/script.js
// 画面の読み込みが終わってから動く処理
document.addEventListener("DOMContentLoaded", ()=>{
    const messageBox = document.querySelector(".message-box");
    const card = document.querySelector(".card");


    // メッセージボックスの演出(育成画面のときだけ実行)
    if(messageBox){
        const fullText = messageBox.textContent.trim();

        // 「大成功」が含まれていたらキラキラ協調！
        if(fullText.includes("大成功")) messageBox.classList.add("great-success");

        // 「暴走」が含まれていたらガタっと揺らす
        if(fullText.includes("暴走")){
             messageBox.classList.add("danger");
             if(card) card.classList.add("shake");
        }

    
    // タイプライター風（1文字ずつ表示する演出)
    messageBox.textContent = "";
    let index = 0;

    function typeWriter(){
        if(index < fullText.length){
            messageBox.textContent += fullText.charAt(index);
            index++;
            setTimeout(typeWriter,25); //25ミリ秒ごとに1文字表示
        }
    }
    typeWriter();
}

// 行動ボタンの連打防止(1回押したら送信中は押せないようにする)
const actionForms = document.querySelectorAll("form");
actionForms.forEach(form =>{
    form.addEventListener("submit",()=>{
        const buttons = form.querySelectorAll("button");
        buttons.forEach(btn =>{
            // 見た目も少し薄くして処理中であることを伝える
            btn.style.opacity = "0.6";
            btn.style.pointerEvents = "none";
            });
        });
    });
});