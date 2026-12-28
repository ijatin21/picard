# Picard, the next-generation MusicBrainz tagger
#
# Copyright (C) 2026 Jatin Sharma
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, see <https://www.gnu.org/licenses/>.


"""Interactive HTML review page for MusicBrainz release/recording seeding."""

from collections.abc import Mapping
from html import escape
from typing import TYPE_CHECKING

from picard import PICARD_APP_NAME
from picard.browser.auth_responses import (
    COLORS,
    logo_svg,
)
from picard.i18n import gettext as _
from picard.util import format_time


if TYPE_CHECKING:
    from picard.browser.addrelease import SeedingOptions


_PAGE_TEMPLATE = '''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="/favicon.ico">
<title>{page_title}</title>
<style>
* {{ box-sizing: border-box; }}
body {{
  margin: 0;
  padding: 1.5rem 1rem 3rem;
  background: {colors.background};
  color: {colors.text};
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  line-height: 1.5;
}}
.container {{
  max-width: 52rem;
  margin: 0 auto;
}}
header {{
  display: flex;
  align-items: center;
  gap: 0.9rem;
  margin-bottom: 1.25rem;
}}
.logo {{
  display: block;
  width: 44px;
  height: 44px;
  flex-shrink: 0;
}}
h1 {{
  font-size: 1.35rem;
  margin: 0;
  color: {colors.ok};
}}
.subtitle {{
  margin: 0.15rem 0 0;
  color: {colors.hint};
  font-size: 0.9rem;
}}
.panel {{
  background: #ffffff;
  border: 1px solid #e4dec0;
  border-radius: 8px;
  padding: 1.1rem 1.25rem;
  margin-bottom: 1.1rem;
}}
.panel h2 {{
  font-size: 1rem;
  margin: 0 0 0.85rem;
  color: {colors.ok};
}}
.options-grid {{
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr));
  gap: 0.85rem 1.1rem;
  align-items: end;
}}
.field label {{
  display: block;
  font-size: 0.85rem;
  font-weight: 600;
  margin-bottom: 0.3rem;
}}
.field select,
.field input[type="text"] {{
  width: 100%;
  padding: 0.4rem 0.55rem;
  border: 1px solid #cfc9ad;
  border-radius: 5px;
  font-size: 0.9rem;
  background: #ffffff;
  color: {colors.text};
}}
.field input[type="text"]:disabled {{
  background: #f4f2e8;
  color: {colors.hint};
}}
.checkbox-row {{
  display: flex;
  align-items: center;
  gap: 0.45rem;
  font-size: 0.9rem;
  font-weight: 600;
  padding-bottom: 0.35rem;
}}
.inline-check {{
  display: flex;
  align-items: center;
  gap: 0.4rem;
  font-size: 0.85rem;
  font-weight: 600;
  margin-bottom: 0.3rem;
}}
.options-actions {{
  display: flex;
  align-items: center;
  gap: 0.85rem;
  margin-top: 0.95rem;
}}
.btn-secondary {{
  padding: 0.4rem 0.85rem;
  border: 1px solid {colors.ok};
  border-radius: 5px;
  background: #ffffff;
  color: {colors.ok};
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
}}
.btn-secondary:hover {{
  background: #f7eef9;
}}
.reset-link {{
  font-size: 0.86rem;
  color: {colors.hint};
}}
.meta-list {{
  display: grid;
  grid-template-columns: max-content 1fr;
  gap: 0.35rem 1rem;
  margin: 0;
  font-size: 0.92rem;
}}
.meta-list dt {{
  font-weight: 600;
  color: {colors.hint};
}}
.meta-list dd {{
  margin: 0;
}}
.artist-chip {{
  display: inline-block;
  padding: 0.05rem 0.4rem;
  border-radius: 4px;
  background: #f4ebf6;
  border: 1px solid #e0c8e5;
}}
.linked-badge {{
  display: inline-block;
  margin-left: 0.2rem;
  padding: 0.02rem 0.3rem;
  border-radius: 3px;
  font-size: 0.72rem;
  font-weight: 600;
  color: {colors.ok};
  background: #ede0f0;
  vertical-align: middle;
}}
.join-phrase {{
  white-space: pre;
  color: {colors.hint};
}}
.medium-heading {{
  font-size: 0.92rem;
  font-weight: 600;
  margin: 1rem 0 0.4rem;
  color: {colors.text};
}}
table.tracks {{
  width: 100%;
  border-collapse: collapse;
  font-size: 0.9rem;
}}
table.tracks th,
table.tracks td {{
  text-align: left;
  padding: 0.4rem 0.5rem;
  border-bottom: 1px solid #eee9d3;
  vertical-align: top;
}}
table.tracks th {{
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  color: {colors.hint};
}}
table.tracks td.num,
table.tracks td.len {{
  white-space: nowrap;
  color: {colors.hint};
  width: 1%;
}}
.submit-bar {{
  display: flex;
  justify-content: flex-end;
}}
.submit-btn {{
  padding: 0.6rem 1.3rem;
  border: none;
  border-radius: 6px;
  background: {colors.ok};
  color: #ffffff;
  font-size: 0.96rem;
  font-weight: 600;
  cursor: pointer;
}}
.submit-btn:hover {{
  background: #5e1569;
}}
.submit-btn:disabled {{
  opacity: 0.5;
  cursor: not-allowed;
}}
.submit-btn:disabled:hover {{
  background: {colors.ok};
}}
</style>
</head>
<body>
<main class="container">
  <header>
    <span class="logo" role="img" aria-label="MusicBrainz Picard">{logo}</span>
    <div>
      <h1>{title}</h1>
      <p class="subtitle">{subtitle}</p>
    </div>
  </header>

  <section class="panel">
    <h2>{options_heading}</h2>
    <form id="seeding-options-form" action="/add" method="get">
      <input type="hidden" name="token" value="{token}">
      <div class="options-grid">
        <div class="field">
          <label class="checkbox-row">
            <input type="hidden" name="split_artists" value="0">
            <input type="checkbox" id="split_artists" name="split_artists" value="1"{split_checked}>
            {split_artists_label}
          </label>
        </div>
        <div class="field">
          <label for="artist_tag">{artist_tag_label}</label>
          <select id="artist_tag" name="artist_tag">
            {artist_tag_options}
          </select>
        </div>
        <div class="field">
          <label class="inline-check">
            <input type="checkbox" id="override_join_phrase"{join_override_checked}>
            {join_phrase_label}
          </label>
          <input type="text" id="join_phrase" name="join_phrase" value="{join_phrase_value}" placeholder="{join_phrase_placeholder}"{join_input_disabled}>
        </div>
        {date_tag_field}
      </div>
      <div class="options-actions">
        <button type="submit" class="btn-secondary">{update_label}</button>
        <a class="reset-link" href="/add?token={token}">{reset_label}</a>
      </div>
    </form>
  </section>

  <section class="panel">
    <h2>{preview_heading}</h2>
    {preview_html}
  </section>

  <div class="submit-bar">
    <form action="{action}" method="{method}">
      {form_data}
      <input type="submit" class="submit-btn" value="{submit_label}">
    </form>
  </div>
</main>
<script>
(function () {{
  var form = document.getElementById('seeding-options-form');
  if (!form) return;
  var split = document.getElementById('split_artists');
  var artistTag = document.getElementById('artist_tag');
  var dateTag = document.getElementById('date_tag');
  var overrideJoin = document.getElementById('override_join_phrase');
  var joinInput = document.getElementById('join_phrase');
  var submitBtn = document.querySelector('.submit-btn');

  function submitOptions() {{
    form.submit();
  }}

  function markStale() {{
    if (submitBtn) submitBtn.disabled = true;
  }}

  if (overrideJoin) overrideJoin.addEventListener('input', markStale);
  if (joinInput) joinInput.addEventListener('input', markStale);
  window.addEventListener('pageshow', function () {{
    form.reset();
    if (overrideJoin && joinInput) joinInput.disabled = !overrideJoin.checked;
    if (submitBtn) submitBtn.disabled = false;
  }});

  if (split) split.addEventListener('change', submitOptions);
  if (artistTag) artistTag.addEventListener('change', submitOptions);
  if (dateTag) dateTag.addEventListener('change', submitOptions);
  if (overrideJoin && joinInput) {{
    overrideJoin.addEventListener('change', function () {{
      joinInput.disabled = !overrideJoin.checked;
      if (overrideJoin.checked) {{
        joinInput.focus();
      }} else {{
        submitOptions();
      }}
    }});
  }}
}})();
</script>
</body>
</html>
'''


def _render_select_options(choices: list[tuple[str, str]], selected: str) -> str:
    parts = []
    for value, label in choices:
        sel = ' selected' if value == selected else ''
        parts.append(f'<option value="{escape(value)}"{sel}>{escape(label)}</option>')
    return ''.join(parts)


def _format_artist_credit(data: Mapping[str, str], prefix: str, single_mbid: str = '') -> str:
    parts = []
    i = 0
    while f'{prefix}.names.{i}.name' in data:
        name = data[f'{prefix}.names.{i}.name']
        mbid = data.get(f'{prefix}.names.{i}.mbid', '')
        if not mbid and i == 0 and single_mbid and f'{prefix}.names.1.name' not in data:
            mbid = single_mbid
        if name:
            parts.append(f'<span class="artist-chip">{escape(name)}</span>')
            if mbid:
                parts.append(f'<span class="linked-badge" title="{escape(mbid)}">{escape(_("MBID"))}</span>')
        join_phrase = data.get(f'{prefix}.names.{i}.join_phrase', '')
        if join_phrase:
            parts.append(f'<span class="join-phrase">{escape(join_phrase)}</span>')
        i += 1
    return ''.join(parts) or escape(_("(empty)"))


def _format_release_date(data: Mapping[str, str]) -> str:
    year = data.get('events.0.date.year', '')
    month = data.get('events.0.date.month', '')
    day = data.get('events.0.date.day', '')
    parts = []
    if year:
        parts.append(year)
        if month:
            parts.append(month.zfill(2))
            if day:
                parts.append(day.zfill(2))
    date_str = '-'.join(parts)
    country = data.get('events.0.country', '')
    if date_str and country:
        return f'{date_str} ({country})'
    return date_str or country


def _format_labels(data: Mapping[str, str]) -> str:
    items = []
    i = 0
    while f'labels.{i}.name' in data or f'labels.{i}.catalog_number' in data:
        label = data.get(f'labels.{i}.name', '')
        catno = data.get(f'labels.{i}.catalog_number', '')
        if label and catno:
            items.append(f'{label} ({catno})')
        elif label or catno:
            items.append(label or catno)
        i += 1
    return ', '.join(items)


def _format_track_length(length_str: str) -> str:
    if length_str.isdigit():
        ms = int(length_str)
        if ms > 0:
            return format_time(ms)
    return ''


def _render_meta_rows(rows: list[tuple[str, str, bool]]) -> str:
    html_rows = []
    for label, value, is_raw_html in rows:
        if not value:
            continue
        rendered = value if is_raw_html else escape(value)
        html_rows.append(f'<dt>{escape(label)}</dt><dd>{rendered}</dd>')
    return f'<dl class="meta-list">{"".join(html_rows)}</dl>'


def _render_release_preview(data: Mapping[str, str]) -> str:
    meta_rows = [
        (_("Title"), data.get('name', ''), False),
        (_("Artist"), _format_artist_credit(data, 'artist_credit'), True),
        (_("Release date"), _format_release_date(data), False),
        (_("Language"), data.get('language', ''), False),
        (_("Barcode"), data.get('barcode', ''), False),
        (_("Label"), _format_labels(data), False),
    ]
    parts = [_render_meta_rows(meta_rows)]

    disc = 0
    while f'mediums.{disc}.track.0.name' in data:
        disc_name = data.get(f'mediums.{disc}.name', '')
        disc_format = data.get(f'mediums.{disc}.format', '')
        heading = _("Medium %d") % (disc + 1)
        extras = [item for item in (disc_format, disc_name) if item]
        if extras:
            heading = f'{heading} — {" · ".join(extras)}'
        parts.append(f'<div class="medium-heading">{escape(heading)}</div>')

        track_rows = []
        track = 0
        while f'mediums.{disc}.track.{track}.name' in data:
            prefix = f'mediums.{disc}.track.{track}'
            number = data.get(f'{prefix}.number', '')
            title = data.get(f'{prefix}.name', '')
            artist_html = _format_artist_credit(data, f'{prefix}.artist_credit')
            length = _format_track_length(data.get(f'{prefix}.length', ''))
            track_rows.append(
                f'<tr><td class="num">{escape(number)}</td>'
                f'<td>{escape(title)}</td>'
                f'<td>{artist_html}</td>'
                f'<td class="len">{escape(length)}</td></tr>'
            )
            track += 1

        parts.append(
            '<table class="tracks">'
            f'<thead><tr><th>{escape(_("#"))}</th><th>{escape(_("Title"))}</th>'
            f'<th>{escape(_("Artist"))}</th><th>{escape(_("Length"))}</th></tr></thead>'
            f'<tbody>{"".join(track_rows)}</tbody></table>'
        )
        disc += 1

    return ''.join(parts)


def _render_recording_preview(data: Mapping[str, str]) -> str:
    meta_rows = [
        (_("Title"), data.get('edit-recording.name', ''), False),
        (
            _("Artist"),
            _format_artist_credit(data, 'edit-recording.artist_credit', single_mbid=data.get('artist', '')),
            True,
        ),
        (_("Length"), data.get('edit-recording.length', ''), False),
    ]
    return _render_meta_rows(meta_rows)


def render_review_page(
    *,
    title: str,
    action: str,
    method: str,
    submit_label: str,
    form_data: Mapping[str, str],
    form_inputs_html: str,
    token: str,
    options: 'SeedingOptions',
    is_release: bool,
) -> str:
    """Render the interactive review page for seeding metadata to MusicBrainz."""
    artist_tag_choices = [
        ('auto', _("Auto")),
        ('artists', _("Plural (artists / albumartists)")),
        ('artist', _("Singular (artist / albumartist)")),
    ]
    date_tag_field = ''
    if is_release:
        date_tag_choices = [
            ('auto', _("Auto (releasedate, then date)")),
            ('releasedate', _("releasedate only")),
            ('date', _("date only")),
        ]
        date_tag_field = (
            '<div class="field">'
            f'<label for="date_tag">{escape(_("Date tag"))}</label>'
            '<select id="date_tag" name="date_tag">'
            f'{_render_select_options(date_tag_choices, options.date_tag)}'
            '</select>'
            '</div>'
        )

    preview_html = _render_release_preview(form_data) if is_release else _render_recording_preview(form_data)
    join_override = options.join_phrase is not None

    return _PAGE_TEMPLATE.format(
        page_title=escape(f'{title} — {PICARD_APP_NAME}'),
        colors=COLORS,
        logo=logo_svg(),
        title=escape(title),
        subtitle=escape(_("Review seeding options before submitting to MusicBrainz.")),
        options_heading=escape(_("Seeding options")),
        token=escape(token),
        split_checked=' checked' if options.split_artists else '',
        split_artists_label=escape(_("Split multiple artists")),
        artist_tag_label=escape(_("Artist source tag")),
        artist_tag_options=_render_select_options(artist_tag_choices, options.artist_tag),
        join_override_checked=' checked' if join_override else '',
        join_phrase_label=escape(_("Override join phrase")),
        join_phrase_value=escape(options.join_phrase or ''),
        join_phrase_placeholder=escape(_("e.g. ' & ' or empty")),
        join_input_disabled='' if join_override else ' disabled',
        date_tag_field=date_tag_field,
        update_label=escape(_("Update preview")),
        reset_label=escape(_("Reset defaults")),
        preview_heading=escape(_("Preview")),
        preview_html=preview_html,
        action=escape(action),
        method=escape(method),
        form_data=form_inputs_html,
        submit_label=escape(submit_label),
    )
