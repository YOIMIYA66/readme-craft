<!-- Optional Block: Synchronized Micro-GIF Matrix Grid (3-Column Responsive Table) -->
<!-- Performance Budget: Keep each cell GIF <= 350 KB (e.g., 760x360 @ 15fps via templates/demos/vhs-micro-feature.tape) so total grid stays <= 1.0 MB. -->

## Interactive States & Themes

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/assets/state-1.gif" width="100%" alt="State 1: Discovery and preflight" /><br />
      <sub><strong>1. Preflight</strong> · Zero-mutation dry-run</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/assets/state-2.gif" width="100%" alt="State 2: Live execution" /><br />
      <sub><strong>2. Execute</strong> · Streaming progress & diffs</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/assets/state-3.gif" width="100%" alt="State 3: Verification complete" /><br />
      <sub><strong>3. Verify</strong> · Deterministic audit report</sub>
    </td>
  </tr>
</table>

<!--
Tips:
1. Keep all 3 GIFs the exact same pixel aspect ratio (e.g., 16:9 or 760x360) so rows align cleanly on desktop and mobile.
2. Optimize with `gifsicle -O3 --colors 128 --lossy=60 in.gif -o out.gif` to stay under the <= 350 KB per-cell budget.
3. For 2-column command showcases, drop the third `<td>` and change `width="33%"` to `width="50%"`.
-->
