#!/usr/bin/env bash
# A callout inside details, whose HTML the details' Markdown drops.
printf '\n{{%% details title="More" %%}}\n{{< callout >}}Hidden.{{< /callout >}}\n{{%% /details %%}}\n' >> content/guidelines/parking/index.md
