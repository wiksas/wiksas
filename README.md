I build web apps in PHP and JavaScript, and systems projects in C.

![Profile views](https://komarev.com/ghpvc/?username=wiksas&label=Profile+views&color=c40d12&style=flat)

<a href="https://github.com/wiksas?tab=repositories"><img src="assets/stats.svg" width="100%" alt="wiksas's GitHub stats, updated daily: current and longest streak, contributions per day over the last 90 days, commits, active days, pull requests and public repositories."></a>

## KOMOREBI

<a href="https://github.com/wiksas/wdpai-project"><img src="assets/komorebi.gif" width="100%" alt="KOMOREBI on a computer and a phone: scrolling through a bonsai collection, then switching between the light and dark theme."></a>

A care journal for people who keep bonsai. Each tree gets its own card with photos and history, plus a care schedule worked out from the rules for its species. If the leaves look wrong, upload a photo and a vision model running locally suggests a likely cause and what to do next.

The studio turns a photo of your tree into a 3D model, so you can bend or cut a branch there before you touch the real one. You can also open your profile to other keepers and see their trees.

I wrote it in plain PHP 8.3 with my own MVC layer, on PostgreSQL and Docker. The interface is in Polish and English.

[Read the code and run it with Docker](https://github.com/wiksas/wdpai-project)

## Marry with Harp

<a href="https://marrywithharp.pl/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/marry-with-harp-still.webp"><img src="assets/marry-with-harp.webp" width="100%" alt="marrywithharp.pl on a computer and a phone, scrolling from the opening photo of the harpist through her story and recordings to the gallery."></picture></a>

The website of Justyna Sasnal, who plays the Celtic harp at weddings in and around Kraków. Couples can listen to her recordings, look through the repertoire and packages, and ask about their date.

As you scroll, harp strings draw themselves and the photos open up. Those effects are CSS scroll-driven animations with no library behind them, and browsers without support get the same page standing still. The site is plain HTML, CSS and a little JavaScript, and a small Cloudflare Worker streams the recordings so you can skip through them on an iPhone too.

[Visit marrywithharp.pl](https://marrywithharp.pl/)

## Squash counter

<a href="https://wiksas.github.io/squash-licznik/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/squash-still.webp"><img src="assets/squash.webp" width="100%" alt="A match scored on a phone while a watch and a computer follow: each tap adds a point and moves the ball to the next service box, the app calls match ball and the winner, then shows Elo and serve statistics."></picture></a>

A scoreboard for squash that you keep by the court. Tap the player who won the rally, and it adds the point and moves the ball to the box the next serve comes from. It also calls game and match ball and times the two-minute break between games.

Finished matches show how each game went, rally by rally. They feed the statistics too: head-to-head record, Elo ranking, points won on serve, longest streaks and comebacks.

It runs in the browser on a phone, Apple Watch and computer, and works offline. Share a link and your devices show the same matches. Each match is an append-only log, so points tapped on two devices merge and neither overwrites the other. It is plain JavaScript with no framework, and the interface is in Polish. I'm also writing a native [Apple Watch app](https://github.com/wiksas/squash-licznik/tree/watch-app) in Swift.

[Open the counter](https://wiksas.github.io/squash-licznik/)

## Kaiten-zushi

<a href="https://github.com/wiksas/kaiten-zushi"><img src="assets/kaiten.svg" width="100%" alt="A sushi restaurant from above: the cook puts plates on a belt that moves one place every second, guests at the counter and at tables for one to four take them off, and special orders reach the cook as tickets through a message queue."></a>

A conveyor-belt sushi restaurant simulated in C on Linux. The cook, the belt, the manager and every group of guests are separate processes, and each guest is a thread.

The belt is 24 plates in shared memory, guarded by System V semaphores, and it moves one place every second. A table can also order something special. The order reaches the cook through a message queue, and only the group that ordered it can take that plate off the belt.

[Read the code](https://github.com/wiksas/kaiten-zushi)
