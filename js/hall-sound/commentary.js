// The Hour record's two commentators: Dana (A) calls it, Hugh (B) used to ride it. Computer-made voices (audio/hall/SOURCES.md).
// To remove them for good, delete this file and audio/hall/voices.mp3, then run npm run routes:build: the hall goes on without them. [hour sound, 30 Dec 2026]
//
//   SCRIPT   { name: { who, text, heat 0-1, gap } }   gap: seconds after the line before it; below zero they cut in
//   COUNT    where the beat falls inside each spoken number, ten to one (seconds)
//   line(name, base) → a promise of that line's mp3, cut from the one file; fetchVoices(base) fetches it ahead
export const SCRIPT = {
  "A-early-up": { who: 'A', heat: 0.8, gap: 0, text: "Oh, hello! Hello! There's a kick! There is a kick from our rider, and it's early for that, Hugh!" },
  "A-early-steady": { who: 'A', heat: 0.45, gap: 0, text: "Round they come again, and honestly, Hugh, you could set your watch by this." },
  "A-early-down": { who: 'A', heat: 0.4, gap: 0, text: "Hm. Now, the power's come down a touch there, Hugh. Anything to worry about?" },
  "A-middle-up": { who: 'A', heat: 0.9, gap: 0, text: "Wait, wait, wait, look at this! Look at this! Half an hour in, and the power is going up!" },
  "A-middle-steady": { who: 'A', heat: 0.35, gap: 0, text: "Another lap, another one just like it. It's gone very quiet in here, hasn't it?" },
  "A-middle-down": { who: 'A', heat: 0.6, gap: 0, text: "Oh, that one hurt. That one really hurt, you can see it, the shoulders are starting to rock." },
  "A-late-up": { who: 'A', heat: 1, gap: 0, text: "They're going again! They are going again! Oh my word, Hugh, where has this come from? Look at that speed!" },
  "A-late-steady": { who: 'A', heat: 0.85, gap: 0, text: "Under ten minutes, and the pace has not budged! It has not budged! How are they doing this?" },
  "A-late-down": { who: 'A', heat: 0.9, gap: 0, text: "Oh no. Oh no, no, no, it's slipping! The speed is coming down, and there's still time on that clock!" },
  "B-up-ahead": { who: 'B', heat: 0.45, gap: -0.15, text: "Well, they're already ahead of their best hour, so this is just greedy. I love it." },
  "B-up-level": { who: 'B', heat: 0.5, gap: -0.15, text: "They're dead level with their best hour, Dana. This is the move. This could be the one that does it." },
  "B-up-behind": { who: 'B', heat: 0.5, gap: -0.15, text: "They're behind their best hour, and they know it. And look, that gap's coming down already." },
  "B-steady-ahead": { who: 'B', heat: 0.35, gap: 0.15, text: "And that's ahead of their best hour, you know. They're not even making a fuss about it." },
  "B-steady-level": { who: 'B', heat: 0.45, gap: 0.15, text: "Do you know what's silly? After all that riding, they're dead level with their best hour. There's nothing in it." },
  "B-steady-behind": { who: 'B', heat: 0.35, gap: 0.15, text: "They're a little bit behind their best. It's not a disaster. Two or three watts, that's all it needs." },
  "B-down-ahead": { who: 'B', heat: 0.4, gap: 0.15, text: "No, no, don't panic. They're still ahead of their best hour. That's what the cushion is for." },
  "B-down-level": { who: 'B', heat: 0.45, gap: 0.15, text: "It's level with their best, for now. So they've got to stop this quickly. Easier gear, get the legs spinning." },
  "B-down-behind": { who: 'B', heat: 0.45, gap: 0.15, text: "Yeah, and they were already behind. So forget the hour. Just win the next lap. That's all I'd be saying." },
  "A2-up": { who: 'A', heat: 1, gap: -0.45, text: "Listen to them! Listen to this place! They can see it, Hugh, they can all see it!" },
  "A2-steady": { who: 'A', heat: 0.55, gap: 0.1, text: "You make it sound easy, Hugh!" },
  "A2-down": { who: 'A', heat: 0.9, gap: -0.25, text: "Come on! Come on, dig in, dig in!" },
  "B2-up": { who: 'B', heat: 0.4, gap: -0.1, text: "Just don't sprint. Please, don't sprint." },
  "B2-steady": { who: 'B', heat: 0.45, gap: 0.1, text: "Oh, it's horrible. It's absolutely horrible. But it looks lovely." },
  "B2-down": { who: 'B', heat: 0.4, gap: 0.1, text: "It passes. I promise you, it does pass. You've just got to still be pedaling when it does." },
  "open-0": { who: 'A', heat: 0.85, gap: 0, text: "Good evening, and welcome to the velodrome! It is loud, it is hot, and there is not a spare seat in the house!" },
  "open-1": { who: 'B', heat: 0.35, gap: 0.15, text: "And there's one very nervous person down there on the start line." },
  "open-2": { who: 'A', heat: 0.5, gap: 0.2, text: "Sixty minutes, Hugh. One rider, one bike, and that clock up there. What is going through your head?" },
  "open-3": { who: 'B', heat: 0.4, gap: 0.15, text: "Honestly? Why did I agree to this?" },
  "open-4": { who: 'A', heat: 1, gap: -0.1, text: "Here we go, here we go! Three! Two! One! And they're away!" },
  "tunnel-0": { who: 'A', heat: 0.45, gap: 0, text: "Oh, I love this bit. Into the tunnel they go, and it all goes quiet..." },
  "tunnel-1": { who: 'B', heat: 0.35, gap: 0.15, text: "It's the only rest you get, you know. Three seconds where nobody's looking at you." },
  "tunnel-2": { who: 'A', heat: 1, gap: 0, text: "And bang! Out they come! Listen to that!" },
  "lonely-0": { who: 'A', heat: 0.4, gap: 0, text: "Halfway, Hugh. Halfway. What does it feel like, halfway?" },
  "lonely-1": { who: 'B', heat: 0.3, gap: 0.15, text: "Lonely. It's a funny thing to say with all these people here, but it's lonely." },
  "lonely-2": { who: 'A', heat: 0.45, gap: 0.25, text: "So what do you do? Do you count the laps?" },
  "lonely-3": { who: 'B', heat: 0.4, gap: 0.15, text: "Never count the laps. I used to sing. Very badly, in my head, the same song for an hour." },
  "lonely-4": { who: 'A', heat: 0.5, gap: 0.1, text: "Go on, then. What was the song?" },
  "lonely-5": { who: 'B', heat: 0.45, gap: 0.15, text: "I'm not telling you that on air." },
  "legs-0": { who: 'A', heat: 0.45, gap: 0, text: "So what are we looking for now, Hugh? What tells you somebody's in trouble?" },
  "legs-1": { who: 'B', heat: 0.35, gap: 0.15, text: "Watch the hands. When the hands start moving about, the legs have already gone." },
  "legs-2": { who: 'A', heat: 0.45, gap: 0.2, text: "And what about these hands?" },
  "legs-3": { who: 'B', heat: 0.45, gap: 0.15, text: "Still as a statue. That is a good sign. That's a very good sign." },
  "last-0": { who: 'A', heat: 1, gap: 0, text: "Ten minutes! Ten minutes left on that clock, and they are getting to their feet in here! Every single one of them!" },
  "last-1": { who: 'B', heat: 0.5, gap: 0.15, text: "This is where you find out, Dana. Everybody's tired. It's about who can stand it." },
  "last-2": { who: 'A', heat: 0.55, gap: 0.15, text: "What about you, Hugh? Could you stand it?" },
  "last-3": { who: 'B', heat: 0.6, gap: 0.15, text: "I'm struggling just watching!" },
  "chase-0": { who: 'A', heat: 0.9, gap: 0, text: "The gap's coming down! Hugh, the gap is coming down!" },
  "chase-1": { who: 'B', heat: 0.6, gap: -0.2, text: "It is, it is. Four seconds." },
  "chase-2": { who: 'A', heat: 1, gap: -0.15, text: "Three! It was four, now it's three!" },
  "chase-3": { who: 'B', heat: 0.55, gap: -0.15, text: "Don't rush it. Don't rush it now." },
  "chase-4": { who: 'A', heat: 1, gap: -0.3, text: "Two! Two seconds! Oh, this place is going absolutely wild!" },
  "chase-5": { who: 'B', heat: 0.8, gap: -0.35, text: "One more push. Just one more push!" },
  "chase-6": { who: 'A', heat: 1, gap: -0.2, text: "Yes! They've got it! They are ahead of their best! I do not believe what I'm seeing!" },
  "f1": { who: 'A', heat: 1, gap: 0, text: "One minute! One minute left! I can hardly hear myself think!" },
  "f3": { who: 'A', heat: 0.6, gap: 0, text: "Into the tunnel, one last time..." },
  "f4": { who: 'A', heat: 1, gap: 0, text: "Here they come! Here they come! Ahead of their best! They're going to do it, Hugh! They are going to do it!" },
  "f6": { who: 'A', heat: 1, gap: 0, text: "Yes! Yes! That's the hour! That is the hour! They've done it! They have done it!" },
  "f8": { who: 'A', heat: 0.55, gap: 0, text: "Oh, look at them. Look at them. Nothing left, not a thing. Hugh, are you crying?" },
  "f2": { who: 'B', heat: 0.9, gap: 0, text: "Empty it! There's nothing to save it for now! Empty it!" },
  "f5": { who: 'B', heat: 1, gap: -0.4, text: "Go on! Go on, go on, go on!" },
  "f7": { who: 'B', heat: 0.6, gap: 0, text: "Oh, that is wonderful. That is absolutely wonderful." },
  "f9": { who: 'B', heat: 0.35, gap: 0, text: "It's dusty in here." },
};
export const COUNT = [0.144, 0.133, 0.039, 0.145, 0.182, 0.042, 0.04, 0.241, 0.38, 0.01];
// [from, length] in bytes
const PACK = {"A-early-down":[0,36333],"A-early-steady":[36333,33645],"A-early-up":[69978,40749],"A-late-down":[110727,57645],"A-late-steady":[168372,52269],"A-late-up":[220641,56301],"A-middle-down":[276942,49773],"A-middle-steady":[326715,45357],"A-middle-up":[372072,43053],"A2-down":[415125,18093],"A2-steady":[433218,13101],"A2-up":[446319,36717],"B-down-ahead":[483036,42093],"B-down-behind":[525129,54957],"B-down-level":[580086,52653],"B-steady-ahead":[632739,35181],"B-steady-behind":[667920,45933],"B-steady-level":[713853,50157],"B-up-ahead":[764010,44397],"B-up-behind":[808407,42477],"B-up-level":[850884,50733],"B2-down":[901617,46893],"B2-steady":[948510,36525],"B2-up":[985035,22317],"chase-0":[1007352,28269],"chase-1":[1035621,20781],"chase-2":[1056402,25005],"chase-3":[1081407,17901],"chase-4":[1099308,35373],"chase-5":[1134681,21741],"chase-6":[1156422,42669],"f1":[1199091,31341],"f2":[1230432,29421],"f3":[1259853,17517],"f4":[1277370,51693],"f5":[1329063,22893],"f6":[1351956,41709],"f7":[1393665,37293],"f8":[1430958,46125],"f9":[1477083,11373],"last-0":[1488456,50733],"last-1":[1539189,37677],"last-2":[1576866,20205],"last-3":[1597071,15213],"legs-0":[1612284,32685],"legs-1":[1644969,42477],"legs-2":[1687446,12333],"legs-3":[1699779,44013],"lonely-0":[1743792,32877],"lonely-1":[1776669,37869],"lonely-2":[1814538,16557],"lonely-3":[1831095,48621],"lonely-4":[1879716,16557],"lonely-5":[1896273,11949],"n1":[1908222,7341],"n10":[1915563,4269],"n2":[1919832,5805],"n3":[1925637,5613],"n4":[1931250,3693],"n5":[1934943,4077],"n6":[1939020,5037],"n7":[1944057,4461],"n8":[1948518,3501],"n9":[1952019,4845],"open-0":[1956864,49005],"open-1":[2005869,29421],"open-2":[2035290,44205],"open-3":[2079495,22893],"open-4":[2102388,34221],"tunnel-0":[2136609,39981],"tunnel-1":[2176590,39021],"tunnel-2":[2215611,26157]};
export const LINES = Object.keys(PACK);

let file = null;
export function fetchVoices(base) {
  file ||= fetch(new URL('voices.mp3', base)).then((r) => { if (!r.ok) throw new Error(`voices: ${r.status}`); return r.arrayBuffer(); }).catch((err) => { file = null; throw err; });
  return file;
}
export async function line(name, base) { const [from, n] = PACK[name]; return (await fetchVoices(base)).slice(from, from + n); }
