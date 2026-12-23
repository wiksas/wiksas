I build web apps in PHP and JavaScript, and systems projects in C.

![Profile views](https://komarev.com/ghpvc/?username=wiksas&label=Profile+views&color=c40d12&style=flat)

<a href="https://github.com/wiksas?tab=repositories"><img src="assets/stats.svg" width="100%" alt="wiksas's GitHub stats, updated daily: current and longest streak, contributions per day over the last 90 days, commits, active days, pull requests and public repositories."></a>

## KOMOREBI

<a href="https://github.com/wiksas/wdpai-project"><img src="assets/komorebi.gif" width="100%" alt="KOMOREBI on a computer and a phone: scrolling through a bonsai collection, then switching between the light and dark theme."></a>

A care journal for people who keep bonsai. Each tree gets its own card with photos and history, plus a care schedule worked out from the rules for its species. If the leaves look wrong, upload a photo and a vision model running locally suggests a likely cause and what to do next.

The studio turns a photo of your tree into a 3D model, so you can bend or cut a branch there before you touch the real one. You can also open your profile to other keepers and see their trees.

I wrote it in plain PHP 8.3 with my own MVC layer, on PostgreSQL and Docker. The interface is in Polish and English.

[Read the code and run it with Docker](https://github.com/wiksas/wdpai-project)

## Squash counter

<a href="https://wiksas.github.io/squash-licznik/"><img src="assets/squash.png" width="100%" alt="The squash counter at desktop, phone and watch size, showing a match in progress at 9:6."></a>

Tap the player who won the rally. The app keeps the PAR-11 score and tells you who serves next and from which side. It runs in the browser on iPhone, Apple Watch and desktop.

Devices share matches through a link. Every match is an append-only log, so points tapped on two devices merge and neither overwrites the other. It is plain JavaScript with no framework, and the interface is in Polish.

[Open the counter](https://wiksas.github.io/squash-licznik/)

## Kaiten-zushi

<a href="https://github.com/wiksas/kaiten-zushi"><img src="assets/kaiten.gif" width="100%" alt="Diagram of the sushi belt: 24 plates in shared memory move one place every second past the cook, the counter, and tables for one to four guests."></a>

A conveyor-belt sushi restaurant simulated in C on Linux. The cook, the belt, the manager and every group of guests are separate processes, and each guest is a thread.

Plates move through shared memory guarded by System V semaphores. Special orders reach the cook through a message queue.

[Read the code](https://github.com/wiksas/kaiten-zushi)

## Team projects

- [Paper Soccer](https://github.com/wiksas/Paper-Soccer), a Java desktop game for two players or against the computer. I made the interface and the unit tests, Szymon Rafałowski the game logic.
- [PlanMate](https://github.com/wiksas/PlanMate), a to-do app in C++ written with Bartłomiej Rojek.
