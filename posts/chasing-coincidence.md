---
title: "Chasing Coincidence: a NeurIPS 2026 Retrospective"
date: 2026-12-20
slug: chasing-coincidence
summary: "Statisticians study correlation and covariance. Computational and corpus linguists study co-occurrence, collocation, and colexification."
image: assets/img/blog/chasing-coincidence-hero-logo.jpg
css: ../css/airlog.css, ../css/chasing-coincidence.css
---

Statisticians study correlation and covariance. Computational and corpus linguists study co-occurrence, collocation, and colexification. Physicians study concomitant symptoms, coinfection, and document comorbidities. Virtually every empirical discipline takes great pains to rule out coincidence, which is a phenomenon I reflected on much during my time at NeurIPS 2026.

Perhaps it was the contemplative spirit of the times, but I found myself encountering coincidence often during my week in Sydney. Consequently, I enjoyed a little recreational numerology and have prepared this blog post to share my findings. This conference retrospective is going to be shorter and less essayic than <a href="acl2026-hallway-track.html">the last</a> because I'm pretty worn out from (1) trans-Pacific conference travel (2) conference activities (3) final exams, and (4) PhD applications. I am very fried and looking forward to un-frying over the holiday break.

<figure class="cc-hero">
  <img src="../assets/img/blog/chasing-coincidence-hero-logo.jpg" alt="The NeurIPS logo, lightly altered: its crescent of purple blobs joined by gooey necks, beside the words “Anna went to Neural Information Processing Systems 2026.” Fourteen tiny purple-tinted Annas stand waist-deep in the blobs: giving thumbs up from the front and from behind in her “GOTO brezgis.com” shirt, holding up her conference badge, blowing a kiss over her shoulder, pulling a wide-eyed goofy face, grinning in selfies, and three deadpan floating heads from a bus-window reflection." width="1800" height="825">
  <figcaption>I came up with the idea for this image while sleep-deprived on the plane home.</figcaption>
</figure>

## Crossing the equator

Let's begin with travel. I flew over the Pacific Ocean with the great ambition to get some work done over the plane's wifi. To my credit, I did finish a couple applications in the first few hours from Boston to Houston. But eventually, as we traveled further and further across the ocean, the wifi latency was starting to become a real problem. This, however, became easily the most entertaining part of my trip.

I found that most websites would not reliably load in time to get any useful information from them, but I could phrase a Google search like a conversational prompt and the little browser Gemini instance would reply in cheerful, personalized detail. At first, I thought something like, "I can survive a few hours without wifi!" and began kind of messing around in the terminal. I got as far as making a little random choice word generator based on browser Gemini's instructions.

<figure class="fig-narrow">
  <img src="../assets/img/blog/neurips-plane-wordgen.webp" alt="Screenshot of Anna's iMessages from the plane on December 4 at 12:40 AM, every one marked “Not Delivered” in red. First a lone “Test,” then: “The plane wifi is so slow that I have rediscovered a love for NLP from first principles,” and “The only thing that works at all is messaging (very slow) and the google gemini through search. I copy pasted some of the text, tokenized it. Now trying to make a small model with it by hand. This is my random choice google gemini machine so far lmao:” Last comes a Python loop, “for num in range(50): print(random.choice(tokens)),” and its output, one word per line: you, timeout, on, run, immediately, have, you, run, an, immediately, whether…" width="1274" height="1274">
  <figcaption>My husband only got the last text and was thoroughly confused.</figcaption>
</figure>

Eventually, the prospective challenge of making Anthropic API calls work over the spotty airplane wifi was too tempting to bear. I then began troubleshooting with browser Gemini, and learned more about wifi networks than I would ever have imagined myself wanting to. Did you know that if you hold option and click the wifi icon (on macOS, sorry Windows users!), it shows a bunch of metrics about your wifi connection? Browser Gemini and I deduced from mine that there was high enough bandwidth, but a very, very long latency. A single round trip to the API was taking about 18 seconds. Text took 7.5 seconds over HTTP.

Finally, after disabling IPv6, setting Node to prefer IPv4, and setting a maximum timeout of 120,000 milliseconds (2 minutes), my very first API call went through. It took 55 seconds to arrive, and I had never, ever been happier. At this point I was content to abandon browser Gemini and began seeing what else I could find out about this wifi business with Claude. One fun thing was making a graph for the wifi latency and watching it rise and fall as API calls got quicker or slower (It was the quickest when it seemed that everyone on the plane was sleeping). Another was finding that the plane's wifi portal exposed the GPS position of the plane, so I could watch and record the plane's position in real time.

I crossed the equator at UTC 8:33, or 3:33 Boston time. What an interesting number! If anyone has watched Schoolhouse Rock, then they know that *3 is a magic number*. And the number 3 has significance in many global cultures. I thought about how at 1:11 (AM or PM), people tell you to make a wish. I wonder if you can factor the time into 3 * (1:11), yielding 3 wishes like the genie in Aladdin. In this case, a 24-hour day gives up to 10 opportunities for wish-making, with the amount of wishes increasing by 1 to 5 through the 12 hour window. I wished for nothing except for sleep, which happened eventually, and I woke up as the cabin lights came up for breakfast, 2 hours ahead of our arrival in Auckland.

<figure class="airlog" id="airlog">
  <div class="airlog-panel">
    <p class="airlog-title">Seconds to load a test page over the plane’s wifi</p>
    <p class="airlog-sub">Air New Zealand NZ29, Houston to Auckland, December 4, 2026. One sample every 30 seconds for the two hours my laptop was logging.</p>
    <svg class="airlog-chart" role="img" aria-label="Line chart of how long a small test page took to load over the plane's wifi, from 06:42 to 08:40 UTC. It took roughly 4 to 10 seconds, with one spike near 20, until about 07:30 UTC, then settled between 1 and 2 seconds. A marker shows the equator crossing at 08:33 UTC."></svg>
    <div class="airlog-tip"></div>
  </div>
  <div class="airlog-panel" id="airlog-map">
    <p class="airlog-title">Boston to Sydney, by way of Houston and Auckland</p>
    <p class="airlog-sub">The solid line is my recorded position, from 9.7°N, 121.9°W down across the equator to 0.7°S, 134.7°W: about 1,800 km in just under two hours. The rest is drawn as great-circle paths.</p>
    <svg class="airlog-map" role="img" aria-label="Map of the Pacific showing the route from Boston to Houston, Houston to Auckland, and Auckland to Sydney. A solid segment over the eastern Pacific, from about 10 degrees north to just south of the equator, is the logged part of the Houston to Auckland flight. Markers show the equator crossing at 134 degrees west and the estimated crossing of the International Date Line north-east of New Zealand."></svg>
    <ul class="airlog-legend">
      <li><svg viewBox="0 0 30 10" aria-hidden="true"><line x1="1" x2="29" y1="5" y2="5" stroke="#2F6DB0" stroke-width="3" stroke-linecap="round"/></svg>My recorded position</li>
      <li><svg viewBox="0 0 30 10" aria-hidden="true"><line x1="1" x2="29" y1="5" y2="5" stroke="#8A8A8A" stroke-width="1.5" stroke-dasharray="1.5 4.5" stroke-linecap="round"/></svg>Great-circle path (not recorded)</li>
    </ul>
  </div>
</figure>

<script src="../js/airlog-data.js"></script>
<script src="../js/airlog.js"></script>

## A chance encounter

My next coincidence happened during the second keynote. Looking for a place to sit, I chose a row right on the edge of the second tier. I sat in seat 42, because it was a normal distance from other people, and because 42 is among other things, the meaning of life and a popular random seed. It wasn't long before someone came to sit exactly next to me. I look to my left, and there is a fairly prominent NLP researcher. Why me? Did I seem friendly enough? Did I seem like I would not bother him? There were other seats available nearby.

Do you know that Weird Al parody song called Trapped in the Drive-Thru? It goes like, "*Well, he looks at me. And I look at him. And he looks at me. And I look at him...*". It felt exactly like that part of the song in the 30,000 milliseconds that I estimate we looked at each other. Eventually I said, "Hello." And thus began an awkward but seemingly successful interaction with a leading scholar of my field. I did not mention that I was applying to his department for doctoral study. The situation seemed fraught as it was.

<figure>
  <img src="../assets/img/blog/keynote-seats-41-42.webp" alt="Two pencil doodles, drawn as bare lines, sitting side by side in red theater recliners with a black armrest and cupholder between them. Ornate brass plates on the headrests read 41 on the left and 42 on the right; plate 42 radiates golden sunbeams and sparkles. In seat 41, a stick figure with heavy-lidded eyes and a flat grimace, thoroughly unimpressed. In seat 42, a girl with long hair, enormous round eyes and a huge open-mouthed grin." width="1550" height="1137">
  <figcaption>Artistic rendition of the encounter.</figcaption>
</figure>

## Turning 25

On December 9th I turned 25 years old. To celebrate, I went to hear Handel's Messiah at the Sydney Opera House. I was lucky enough to get a seat basically in the center of the concert hall. The sound was beautiful and encompassing. This is one of the rare moments of life where I felt the full awe of the world. I had also heard it once before, in Boston. Hearing it again was like one of those special moments in learning a language where you recognize some vocabulary in context for the first time. Yes, I know you, "He was despis-ed... and reject-ed".

<figure class="fig-pair">
  <div class="fig-pair-imgs">
    <img src="../assets/img/blog/neurips-opera-house-selfie.jpg" alt="Anna in a floral dress taking a selfie on the Sydney waterfront, with the Opera House sails behind her right shoulder, the Harbour Bridge behind her left, and a crowded harbourside bar below.">
    <img src="../assets/img/blog/neurips-concert-hall-selfie.jpg" alt="Anna in a red floral dress taking a selfie from her seat in a full concert hall, the stage and tiers of seating lit behind her.">
  </div>
  <figcaption>Absolutely necessary Sydney tourism photos.</figcaption>
</figure>

I had learned a couple weeks earlier that December 9th is also St. Anna's Day in some Orthodox and Eastern Catholic calendars (incl. Bulgaria, Greece, Romania, and Ukraine). I have virtually no connections to these cultures or languages, but it was fun to think that millions of people far away were celebrating being called Anna. This is especially interesting considering that I applied to legally change my name on my 18th birthday. My name at birth was a very cliche 90s name, and I had always somewhat hated it. So to find this out right before my 25th birthday (7 years into being an Anna) was a very interesting coincidence indeed!

<figure class="fig-narrow">
  <img src="../assets/img/blog/st-anna-aninden.webp" alt="Saint Anna and the child Mary, cut out of an 18th-century Bulgarian icon and thrown a birthday party. Above them hangs a curved deep-pink ribbon banner with gold trim reading „Честит Анинден!“ (“Happy St Anna’s Day!”) in white letters. Both saints keep their gold halos and wear polka-dot party hats with tinsel pompoms; Anna grips a confetti popper that bursts with streamers, Mary holds a yellow balloon, and confetti flies all around them." width="1552" height="1510">
  <figcaption>Saint Anna with the child Mary, from an 18th-century Bulgarian icon (<a href="https://commons.wikimedia.org/wiki/File:Saint_anna_bulgaria_icon.gif" target="_blank" rel="noopener">Wikimedia Commons</a>, public domain). Party supplies added.</figcaption>
</figure>

## The actual reason I came

Finally, I <a href="../research/neurreps-2026-color-geometry.html">presented a poster</a> at the NeurReps Workshop on Symmetry and Geometry in Neural Representations. This was my very first venue acceptance and presentation, so I was both excited and nervous. I had seen people do other things to advertise their paper in the past. I have seen people with the pdf of their paper on the front, and I will never forget the "Ask me about Latent Tokenization" guy at ACL. So a couple days before NeurReps, I custom ordered a tee shirt with my main figure on the front from a local print shop.

It turns out that I needed zero conversational aids at all, because the people of NeurReps were just as eager to talk about model internal representations as I was. I had some excellent conversations, even a few with other people who were working on color representations (go figure!) themselves. Overall, I had a great time at the workshop and some surrounding events. This part isn't a coincidence at all!

<figure class="fig-pair">
  <div class="fig-pair-imgs">
    <img src="../assets/img/blog/neurips-poster-front.jpg" alt="Anna smiling beside her poster, “Language Organizes Color Geometry in Multilingual Encoders,” at the NeurReps workshop at NeurIPS 2026 in Sydney. Her T-shirt is printed with the same red-and-blue heatmap that appears on the poster.">
    <img src="../assets/img/blog/neurips-poster-back.jpg" alt="Anna from behind, facing the poster and giving two thumbs up. The back of her T-shirt reads “GOTO brezgis.com.”">
  </div>
  <figcaption><a href="../research/neurreps-2026-color-geometry.html">Language Organizes Color Geometry in Multilingual Encoders</a></figcaption>
</figure>

## Did anyone go to brezgis.com?

The back of my shirt urges readers to go to brezgis.com. According to the data, mostly I did lol.

<figure class="airlog" id="shirtlog">
  <div class="airlog-panel">
    <p class="airlog-title">Google Analytics for my website</p>
    <p class="airlog-sub">Visits to brezgis.com, December 10 to 18, in Sydney time, leaving out the bots. Each stem is how many pages that visit looked at.</p>
    <svg role="img" aria-label="Timeline from late Wednesday, December 9, to the end of Friday, December 18, Sydney time. Four visits from Sydney, each labeled probably me: 1 am Thursday, home page only; 7 pm Thursday, home page only; 10 pm Thursday, four pages: the home page, the NeurReps acceptance post, the paper page, and Pilgrimage and Precipitation; and midnight Saturday, the home page and the NeurReps acceptance post. A shaded band at 12:30 to 1:30 pm Friday marks the poster session, wearing the shirt, with 0 visits. Two more visits, from elsewhere, are labeled maybe somebody: 1 pm Saturday, December 12, from Singapore on a Mac, home page only; and 6 am Monday, December 14, from Troy, USA, on a desktop computer, the home page and the paper page. After that, nobody, through December 18."></svg>
    <ul class="airlog-legend">
      <li><svg viewBox="0 0 10 10" aria-hidden="true" style="width:10px"><circle cx="5" cy="5" r="4.5" fill="#2F6DB0"/></svg>From Sydney, Safari on an iPhone (like mine)</li>
      <li><svg viewBox="0 0 10 10" aria-hidden="true" style="width:10px"><circle cx="5" cy="5" r="4.5" fill="#C47A2C"/></svg>From somewhere else, on a computer</li>
    </ul>
    <div class="airlog-tip"></div>
  </div>
</figure>

<script src="../js/shirtlog.js"></script>

<p class="post-credits"><small>Theater seats in the keynote drawing: “<a href="https://commons.wikimedia.org/wiki/File:Empty_Movie_Theater_Seats_(54279616742).jpg" target="_blank" rel="noopener">Empty Movie Theater Seats</a>” by Eden, Janine and Jim, <a href="https://creativecommons.org/licenses/by/2.0/" target="_blank" rel="noopener">CC BY 2.0</a>, cropped, faded and renumbered.</small></p>
