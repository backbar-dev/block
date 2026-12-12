#!/usr/bin/env bash
# A callout written with % delimiters, whose HTML Hugo drops with raw HTML
# off.
printf '\n{{%% callout %%}}\nThe car park closes at 7 pm.\n{{%% /callout %%}}\n' >> content/guidelines/parking/index.md
