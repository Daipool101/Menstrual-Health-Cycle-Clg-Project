function calculate(){

let start=document.getElementById("start").value;

let cycle=parseInt(document.getElementById("cycle").value);

let date=new Date(start);

date.setDate(date.getDate()+cycle);

let next=date.toDateString();

document.getElementById("result").innerHTML=

"Next Period: "+next;

saveHistory(start,next);

}

function saveMood(){

let mood=document.getElementById("mood").value;

document.getElementById("moodResult").innerHTML=

"Saved Mood: "+mood;

localStorage.setItem("mood",mood);

}

function saveSymptoms(){

let list="";

document.querySelectorAll(".sym").forEach(s=>{

if(s.checked){

list+=s.value+" ";

}

});

document.getElementById("symptomResult").innerHTML=

"Symptoms: "+list;

localStorage.setItem("symptoms",list);

}

function saveHistory(start,next){

let history=document.getElementById("history");

let li=document.createElement("li");

li.innerHTML="Start: "+start+" | Next: "+next;

history.appendChild(li);

}

function reminder(){

if(Notification.permission!=="granted"){

Notification.requestPermission();

}

new Notification("Period Reminder",{

body:"Your next period may start soon."

});
}
