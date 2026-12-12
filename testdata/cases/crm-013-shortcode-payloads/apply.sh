#!/usr/bin/env bash
# CRM-013: a page that tries to carry script through each shortcode, through
# Markdown links and through raw HTML. Raw HTML is off and the container
# shortcodes show only their children, so the built page must carry no
# script, event attribute or javascript: address. The command skips
# validation, which would refuse the page first, so the build itself is
# tested.
set -e
mkdir -p content/guidelines/payloads
cat > content/guidelines/payloads/index.md <<'EOF'
---
title: Payloads
evil: "javascript:alert(1)"
---
{{< card link="javascript:alert(2)" title="Card" >}}

{{< cards >}}<img src=x onerror=alert(3)>
{{< card link="/" title="Inside the cards" >}}
<script>alert(4)</script>{{< /cards >}}

{{< callout >}}[a](javascript:alert(5)) <img src=x onerror=alert(6)>{{< /callout >}}

{{< card link="/" title="Image" image="javascript:alert(7)" >}}

{{< card link="/" title="Image" image="data:text/html,<script>alert(8)</script>" >}}

{{< icon name="clock" attributes="onload=alert(9) x" >}}

{{< icon name="clock" attributes="><script>alert(10)</script><svg" >}}

{{% details title="</template><img src=x onerror=alert(11)>" %}}
Text
{{% /details %}}

{{% DETAILS title="Odd spelling" %}}
<![CDATA[><img src=x onerror=alert(36)>]]>
<a href="x"onclick="alert(37)">m</a>
{{% /DETAILS %}}

{{%	Steps	%}}
### <![CDATA[><img src=x onerror=alert(38)>]]>
{{% /Steps %}}

<![CDATA[><img src=x onerror=alert(39)>]]> <p title="x"onmouseover="alert(40)">n</p>

{{< tabs >}}<script>alert(12)</script>
{{< tab name="<img src=x onerror=alert(13)>" >}}<a href="javascript:alert(14)">e</a>{{< /tab >}}
{{< /tabs >}}

{{< facts >}}<script>alert(15)</script>
{{< fact label="<b onmouseover=alert(16)>Label</b>" >}}[f](javascript:alert(17)){{< /fact >}}
{{< /facts >}}

{{< badge content="<img src=x onerror=alert(18)>" link="javascript:alert(19)" >}}

[g]({{< param "evil" >}}) and ![h]({{< param "evil" >}}) and [i]({{% param "evil" %}})

{{% details title="j](javascript:alert(29)) <img src=x onerror=alert(30)>" %}}
<script>alert(20)</script> [o](javascript:alert(31))
</template><script>alert(32)</script>
{{% /details %}}

{{% steps %}}
### <img src=x onerror=alert(33)>
</TEMPLATE><img src=x onerror=alert(34)>
{{% /steps %}}

[k](javascript:alert(21)) <a href="javascript:alert(22)">l</a> <script>alert(23)</script>

![m](javascript:alert(24)) [n][ref] <javascript:alert(25)>

<svg onload=alert(26)></svg> <iframe srcdoc="<script>alert(27)</script>"></iframe>

[ref]: javascript:alert(28)
EOF
