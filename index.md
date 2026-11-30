---
layout: default
title:
---

{% assign diaries = site.categories.diary %}
{% if diaries %}
<h2 class="index-heading">さいきんの日記</h2>
<ul class="post-list">
  {% for post in diaries limit: 5 %}
    <li class="post-item">
      <span class="post-item-date">{{ post.date | date: "%Y-%m-%d" }}</span>
      <a class="post-item-link" href="{{ post.url | relative_url }}">{{ post.title }}</a>
    </li>
  {% endfor %}
</ul>
<p class="more-link"><a href="{{ '/diary/' | relative_url }}">日記をぜんぶ見る →</a></p>
{% endif %}

<h2 class="index-heading">記事</h2>
<ul class="post-list">
  {% for post in site.posts %}
    {% unless post.categories contains "diary" %}
    <li class="post-item">
      <span class="post-item-date">{{ post.date | date: "%Y-%m-%d" }}</span>
      <a class="post-item-link" href="{{ post.url | relative_url }}">{{ post.title }}</a>
    </li>
    {% endunless %}
  {% endfor %}
</ul>
