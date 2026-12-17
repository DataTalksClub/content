---
layout: article
path: /academy/sessions/how-i-build-software-with-coding-agents/
title: 'How I Build Software with Claude Code and Other Coding Agents | Hireable With AI recap'
description: 'A family shopping list, a Markdown spec and a prototype. How I used Claude Code and Codex on 30 November.'
og_image: images/academy/og/sessions.png
sitemap: 4
eyebrow: 'Hireable With AI, session 2 recap'
heading: 'How I Build Software with Claude Code and Other Coding Agents'
lead: 'I used a shopping list for my example on 30 November 2026. Everyone at home needed to be able to add things to it while I was at the shop.'
author: Alexey Grigorev
published: '2026-11-30'
related:
  heading: Read next
  links:
  - label: Hireable With AI sessions
    href: /academy/sessions/
join:
  heading: Join the AI Engineering waitlist
  text: The full-time program is planned to start on 5 April 2027.
recording: https://www.youtube.com/watch?v=IRO1RnV5l-c
---

## The shopping list

I started in ChatGPT and asked for one short question at a time. Should we keep the list or start a new one every trip? Do we want to speak the item into the phone? Once I could answer those questions I saved the requirements in Markdown and opened the file in Claude Code.

I don't need a server running all day for this list. I would keep one running for an app people use all day. I asked for a front end with sample data so I could try it before connecting it to the backend. Claude Code was running slowly, so I tried the same file in Codex.

## What happens after the prototype

I usually try it myself first. When I have something I can use, I may put one agent on the spec and another on the implementation. I use a separate agent to check the work, and sometimes one to check a deployment.

## FAQ

### How do I start when my app has a large scope and the backlog is vague?

Start with a page that lists the parts of the app. Write a spec for one part at a time. Try the prototype before you decide which details should go in the backlog.

### Do you give the coding agent the specification at the start?

I give the agent the file before it starts. When I can use the interface I go through the steps and tell it what I'd change.

### Which tools gave you the most usage for the money?

At the time I was using Claude Code and OpenCode Go a lot. I've hit the usage limit with several tools, which is one reason I keep the spec in a file. I've never tried Claude's desktop app. I usually run agents on a remote machine and can close my laptop while they work.

### What would an engineering team look like if agents keep improving?

I think there could be fewer people on a team. Someone still has to work out what people need and try the result before it goes out.

### How would you build a transport management product with an agent?

If you already work in transport, describe the tasks you do there and try them in the prototype. Otherwise find someone who works in transport and ask them to help write the spec and try the interface.

### Could someone join the Academy without a Bildungsgutschein?

We talked about paying for training yourself or asking your employer about a training budget. I was still working out the details. See the [Academy home page](/academy/) for the current program and waitlist information.
