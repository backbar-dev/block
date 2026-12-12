#!/usr/bin/env bash
# Details written with < and a vertical tab around the name, which Hugo
# reads as a space, stops the build, even when validation is skipped.
printf '\n{{<\vdetails\v title="More" >}}\n<img src=x onerror=alert(1)>\n{{< /details >}}\n' >> content/guidelines/parking/index.md
