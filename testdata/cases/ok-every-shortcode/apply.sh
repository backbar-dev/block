#!/usr/bin/env bash
# Every shortcode the content editor offers, written as the editor writes
# it (steps and details with %, the rest with <), passes the checks with
# raw HTML off.
set -e
mkdir -p content/guidelines/every-shortcode
cat > content/guidelines/every-shortcode/index.md <<'EOF'
---
title: Every shortcode
---
{{< facts >}}
{{< fact icon="clock" label="Food" >}}Up to **six** hours before{{< /fact >}}
{{< fact label="Fluids" >}}Until one hour before{{< /fact >}}
{{< /facts >}}

{{< callout type="warning" >}}
If the car park is **full**, use the street parking.
{{< /callout >}}

{{% details title="More about parking" closed="true" %}}
The car park has [two entrances](/guidelines/parking/).
{{% /details %}}

{{< badge content="New" color="blue" >}}

{{< cards >}}
  {{< card link="/guidelines/parking/" title="Parking" icon="clock" subtitle="Where to park" >}}
  {{< card link="/staff/" title="Staff" >}}
{{< /cards >}}

{{% steps %}}

### Find a space

Use **level 2** first.

### Pay

Pay at the machine.

{{% /steps %}}

{{< tabs >}}
  {{< tab name="Weekdays" >}}
  Open from **7 am**.
  {{< /tab >}}
  {{< tab name="Weekends" >}}
  Closed.
  {{< /tab >}}
{{< /tabs >}}
EOF
