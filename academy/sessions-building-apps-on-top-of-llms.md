---
layout: article
path: /academy/sessions/building-apps-on-top-of-llms/
title: 'AI Engineering for Experienced Developers: How to Build Apps on Top of LLMs | Hireable With AI recap'
description: 'Alexey Grigorev builds a marketplace listing from a photo and explains evaluation, monitoring and the full-time AI Engineering program.'
og_image: images/academy/og/sessions.png
sitemap: 4
eyebrow: 'Hireable With AI, session 3 recap'
heading: 'AI Engineering for Experienced Developers: How to Build Apps on Top of LLMs'
lead: 'On 15 December 2026 I showed how an online marketplace could fill out a listing from a photo. I also talked about the full-time program I''m preparing for the Academy.'
author: Alexey Grigorev
published: '2026-12-15'
related:
  heading: Read next
  links:
  - label: Hireable With AI sessions
    href: /academy/sessions/
join:
  heading: Join the AI Engineering waitlist
  text: The full-time program is planned to start on 5 April 2027.
recording: https://www.youtube.com/watch?v=GUH8kAU5MRs
---

## A photo of a cup

The [demo](https://www.youtube.com/watch?v=GUH8kAU5MRs&t=276s) was meant to fill out the title, description, price and category for me. The API wouldn't take the image format. I asked a coding agent to investigate and it changed how the app sends the image.

For this marketplace I'd start with a folder of photos where I already know what's in each one. I'd test the output on that folder before giving the feature to a few sellers. I'd check the logs and see which suggestions people rewrote. If the request fails, the seller can fill in the form.

In a support app, I'd use the same approach with company documents and questions. A support bot might also call a tool. I'd check whether it picked the right tool and whether the rest of the app could still work after an error.

## The full-time AI Engineering program

I chose AI Engineering for the first full-time cohort. The classes will be live online and in English, for experienced developers in Germany.

We'll use retrieval and tool calls in projects. We'll test the outputs, deploy the applications and monitor them. You'll use coding agents in project work and show what you built each week. We'll work on CVs, networking and job applications during the course. Two weeks are for interview practice. The [Academy home page](/academy/) has the dates and funding status.

## FAQ

### Is the full-time program suitable for a designer who knows some Python?

We start with the AI material because I expect you've used Python, Git and Docker already. If you know some Python and haven't built software, it could be hard to keep up.

### Can developers outside Germany follow the material?

I suggested the free [LLM Zoomcamp](https://github.com/DataTalksClub/llm-zoomcamp) to the developer who asked from India. I'm also planning part-time training for people working in teams.

### Will students still write code by hand?

In class we'll implement the basic ideas in Python. Once you've done that, you can ask a coding assistant to do it for your homework and projects. I want you to be able to read the code and tell how data moves through the system.

### Will the course cover production work and system design interviews?

We'll work on AI system design in the projects and in interview practice. We'll use model APIs and see how to serve and fine-tune a model ourselves.

### Why does the full-time course cost more than a short online course?

I checked other providers in Germany when I calculated the cost. Voucher-funded training is assessed per teaching unit. Each unit is 45 minutes. I'm preparing the course for Bildungsgutschein funding.
