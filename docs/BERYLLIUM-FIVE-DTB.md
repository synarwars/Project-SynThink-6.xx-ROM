# Beryllium five-board DTB port inventory

Status: source inventory only; five Linux 6.18 DTBs are NOT yet ported or validated. Do not flash.

Reference: https://github.com/Kaiyaa77Ar/kernel_419_xiaomi_beryllium/tree/HEAD/arch/arm64/boot/dts/xiaomi/beryllium

| Vendor source | qcom,board-id | SoC include |
|---|---|---|
| beryllium-p0-v2.dts | <60 0> | sdm845-v2.dtsi |
| beryllium-p0-v2.1.dts | <60 0> | sdm845-v2.1.dtsi |
| beryllium-p1-v2.1.dts | <61 0> | sdm845-v2.1.dtsi |
| beryllium-p2-v2.1.dts | <62 0> | sdm845-v2.1.dtsi |
| beryllium-mp-v2.1.dts | <69 0> | sdm845-v2.1.dtsi |

IDs above are decimal, as written in the reference. P0 v2 and P0 v2.1 share the board ID; do not collapse them or select by board ID alone. The reference root files include revision-specific pinctrl and board dtsi, display and audio files. They cannot be copied directly into 6.18: vendor downstream bindings and upstream 6.18 drivers differ.

Current 6.18 build has only upstream EBBG and Tianma trees; both have board-id <69 0>. They are panel variants, not the five vendor trees.

## Port gates
1. Compare the five reference trees and transitive includes against 6.18 bindings, including SoC revision, pinctrl, regulators, clocks, interconnect, storage, display, touch and remoteproc.
2. Establish the bootloader's complete matching tuple (including msm-id and any revision/PMIC fields), not just board-id.
3. Port each board's actual differences into 6.18 DTS/DTSI using supported bindings; do not clone one tree and change IDs.
4. Compile all five, inspect resolved properties and reserved memory, and check for duplicate or ambiguous selection. Preserve panel distinctions where required.
5. Verify bootloader packaging/selection and vendor compatibility before physical boot testing. No flashable output until these gates pass.

## Source inheritance finding

The pinned downstream P1 board DTSI includes P0; P2 includes P1; MP includes P2. The pinctrl files follow the same chain. The inspected files contain only the include and license header for P1/P2/MP. This is a source-level observation, not proof that the complete compiled trees are identical: root SoC revision includes and other inherited files still matter.

Build 69 succeeded but its root-property audit returned null for all properties due to an over-escaped regex. The subsequent audit fix requires model, compatible and board-id and checks the inheritance chain. Its next run is not yet verified. No new 6.18 board DTBs have been ported by this change.

## Compiled memory inventory

The build now runs `scripts/audit-compiled-dtb-memory.py` and uploads
`out/audit/compiled-dtb-memory.json`. It records root matching properties,
static reserved-memory ranges and overlapping ranges for each compiled
upstream panel DTB. Dynamic allocations and inherited address-cell defaults
are not resolved by this script. Overlaps require manual interpretation;
the report does not establish safe RAM placement or bootloader selection.

This change does not add the missing five board DTBs. The two upstream
panel trees remain test outputs, not flashable images. Check the next
workflow run for execution results.

## Experimental board scaffolds

The workflow generates and attempts to compile five separate DTS files using
the upstream common tree and the reference board IDs. These are scaffolds
only: all inherit the same upstream SoC/MSM ID and common hardware, including
for P0 v2. They do NOT yet implement the revision-specific SoC, panel, touch,
or vendor bindings. In particular, the two P0 trees cannot be distinguished
by board ID alone. Do not flash or package these as production DTBs.
The existing two upstream panel DTBs remain separate. Compilation results
must be checked in the next Actions run; hardware compatibility is untested.

## Panel combinations (latest)

The experimental generator now preserves the upstream EBBG and Tianma
panel/touch nodes for each of the five board IDs, producing ten candidate
DTS files rather than five panel-less scaffolds. This is not a vendor port.
All candidates still inherit the same upstream SoC and MSM ID; P0 v2
revision matching and actual board differences remain unresolved.
Do not flash or use these for automatic bootloader selection.
The next workflow run must confirm compilation of all ten targets.

## Expanded handoff inventory

The previous run 50954356157 completed successfully. This does not
establish hardware compatibility. The next workflow includes the ten
experimental DTBs in the reserved-memory and handoff inventories,
in addition to the two upstream panel DTBs. The handoff step checks
that all ten experimental outputs exist. Root board-ID checks run
separately. The experimental trees still share upstream hardware
descriptions; revision-specific porting, bootloader selection and
Android vendor compatibility remain unresolved. No flashable boot
image is produced.

## Follow-up: upstream XBL reservation

Runs 50954935002 and 50954906119 completed successfully. This confirms
build execution, not boot on a physical device.

The stable 6.18.63 queue contains upstream commit
511c4fea32708a065e03503c0e4d44f48990c530 (beryllium XBL memory
reservation). The patch describes firmware-dependent XBL placement and
adds a 2 MiB no-map region at 0x85d00000. Reference:
https://kernel.googlesource.com/pub/scm/linux/kernel/git/stable/stable-queue/+/d0b660b9f966006e9f4df6d9a0a61af4e2655522/releases/6.18.63/arm64-dts-qcom-sdm845-xiaomi-beryllium-extend-the-xb.patch

Check the pinned source and compiled DTBs for this upstream fix before
backporting. Do not apply a second reservation if already present, or
assume this alone fixes boot. Firmware version and overlap with other
reserved regions must be checked. The current build is not flashable.

The workflow checksum manifest now includes all ten experimental DTBs
as well as the two upstream panel DTBs.

## XBL verification follow-up

The workflow already applies upstream 511c4fea3270 during configuration
before compiling the pinned kernel snapshot. It is not a new board port.
Run 50955338914 completed successfully for the checksum change.

The new audit-xbl-reservation.py gate checks the compiled 12 DTBs for the
2 MiB no-map reservation at 0x85d00000, and writes xbl-reservation.json.
The next run must pass this new gate; it has not been verified here.
This is a static check of the later-firmware layout only. It does not
establish the actual firmware version, absence of other memory conflicts,
or bootability. Five real board ports and Android vendor compatibility
remain incomplete.

## XBL gate result and overlap inventory

Run 50955906069 succeeded with the XBL reservation check enabled for all
12 DTBs. The memory inventory now also reports static reservations that
intersect the XBL range in xbl_static_overlap_candidates. These are
candidates for review, not automatically errors; dynamic allocations and
firmware memory maps are not covered. Check the next run's audit artifact.
No physical boot or Android vendor compatibility has been verified.

## LDO1 handoff and overlap report

Run 50956350111 succeeded with the XBL overlap inventory enabled.
The workflow now backports regulator-boot-on for PM8998 LDO1, as seen in
Android common 6.18.33 Beryllium DTS. The voltage limits are unchanged.
Reference: https://android.googlesource.com/kernel/common/+/refs/tags/android17-6.18.33_r00%5E2..refs/tags/android17-6.18.33_r00/
This is a targeted upstream-derived change, not a demonstrated fix for the
POCO logo hang. The new build is queued; no device boot test has occurred.

## Early panel and touch drivers

Run 50956994303 completed successfully for the LDO1 change (build only).
The workflow now requests built-in DRM_PANEL_EBBG_FT8719,
DRM_PANEL_NOVATEK_NT36672A, TOUCHSCREEN_NOVATEK_NVT_TS and
TOUCHSCREEN_EDT_FT5X06, and fails if any are not built in after Kconfig
resolution. These match the upstream EBBG and Tianma DTS compatible
strings and driver match tables. This does not establish vendor HAL,
firmware, panel initialization or physical boot compatibility. Check the
next workflow run for the result. No flashable image is produced.

## Five-board revision metadata (latest)

The experimental generator now assigns the reference qcom,msm-id tuple
<321 0x20000> to P0 v2 and <321 0x20001> to P0 v2.1, P1, P2 and MP.
The compiled DTB audit checks both cells as well as board-id for all ten
panel combinations. This is a selection-metadata correction, not a
revision-specific hardware port. The downstream v2 reference also changes
PDC ranges and TLMM interrupt mapping; its pinctrl compatible is
qcom,sdm845-pinctrl-v2, while the pinned upstream 6.18 driver matches
qcom,sdm845-pinctrl. Do not copy the downstream mapping or compatible
without adapting and validating the upstream driver bindings. V2.1 also
has downstream GCC, SMMU and SPMI differences requiring review. No
physical boot or complete five-board port has been verified. Do not flash.

Build 50957805080 completed successfully for the preceding built-in
panel/touch change. The new revision tuple checks require a new run.

## Five-root validation (latest)

The candidate generator now reads each of the five pinned vendor root DTS
files fetched by the workflow, checking its board ID and SoC include before
generating candidates. A mismatch stops generation. This is an identity
check, not a port of the vendor hardware. The ten outputs still share the
upstream hardware description apart from the selection metadata and panel
variants. PDC, TLMM, GCC and other revision-specific bindings remain to be
ported and validated. Do not flash these candidates.

Workflow run 50958782263 was queued at the time of this update; its result
has not yet been verified.

## Five-board comparison

Run 50958782263 succeeded (build and metadata checks only). The workflow
now compares decompiled candidate trees per panel against MP, excluding
root model, board-id and msm-id. Reports and diffs are uploaded under
out/audit/five-board-diffs and five-board-comparison.json. This exposes
shared hardware descriptions rather than treating ten outputs as ten
independent hardware ports. Textual differences can include phandles.
The comparison does not implement the missing revision-specific hardware.
The workflow now also triggers on changes to the board audit script.
Do not flash the experimental candidates.

## Vendor include inventory follow-up

The build now inventories the five fetched vendor root include graphs and
records file hashes, files unique to each board, changes versus MP, and
unresolved includes in out/audit/vendor-board-source-inventory.json.
The audit is limited to the fetched files and does not evaluate conditional
preprocessing or prove that the complete vendor tree has been fetched.
It is a source comparison aid, not a hardware port or boot validation.
The five candidate board families still require revision-specific adaptation.
Do not flash the experimental DTBs.

## Vendor model metadata follow-up

Run 90 (50961426837) succeeded for the preceding inventory build.
The experimental generator now reads and validates the vendor model and
compatible strings from each root, and uses the vendor model in the
experimental output label. It retains upstream compatible strings for
upstream driver matching. This does not port board hardware. The next
build must verify the generator change. All candidates remain non-flashable.

## Board source inheritance follow-up

The reference audit now resolves the board and pinctrl include chains in
source order and records them in vendor-reference.json. The pinned P1,
P2 and MP board and pinctrl files inherit the preceding board; the
inspected files contain no additional board overrides. P0 v2 and v2.1
share those board files but use different SoC revision includes.
This does not establish that their effective hardware descriptions are
identical: SoC includes and other dependencies must still be compared.
The audit does not preprocess DTS or implement a hardware port. The next
CI run must verify this change. All experimental DTBs remain non-flashable.

## Touchscreen pinctrl port (experimental)

The generator now translates the four shared vendor P0 touchscreen pin states
into flat upstream pinctrl states for all five board roots and both panel
variants. The vendor P1/P2/MP pinctrl include chain inherits P0. GPIO31 is
input-enabled in active and suspend; GPIO32 retains the vendor active-high
and suspend-low settings. This is a limited source adaptation, not a full
board port. Other vendor pinctrl groups and device bindings remain unported.
The generator checks the pinned vendor values before emitting the states.
CI must compile and validate the result; hardware boot is untested. Do not
flash these experimental DTBs.

## Shared DSI pinctrl adaptation

Run 102 completed successfully for the preceding touchscreen adaptation.
The generator now also translates the vendor P0 DSI active/suspend pin group
(GPIO6 and GPIO10) into upstream flat pinctrl states and attaches them to
DSI controller 0 on all five experimental boards. Active: 8 mA, bias disabled;
suspend: 2 mA, pull-down. The vendor pinctrl inheritance is shared by all five.
The source values are checked before generation. This is a limited adaptation,
not a complete board port; the next CI run must verify compilation. Do not
flash these experimental DTBs; boot and hardware behavior remain unverified.

## Shared FPC reset states

The generator now emits vendor-derived GPIO37 reset-low and active-high
pinctrl states (2 mA, bias disabled) for the five board families and both
panels. These are definitions only: no FPC driver consumer has been added.
The vendor FPC driver and its binding must be ported before these states
can be used. This is not a fingerprint implementation or a boot fix.
A follow-up commit corrects escaping in the generator; CI must verify it.
Do not flash the experimental DTBs.

## Shared fingerprint supply (experimental)

The generator now validates the vendor P0 fp_vdd_vreg definition and adds a
fixed regulator on GPIO94 (active high, always on, 4000 us startup delay) to
all five board families and both panel variants. The vendor board include
chain shares this definition. This is a supply description only: no FPC or
Goodix driver or consumer has been ported. Verify the compiled tree and
regulator behavior on hardware before any deployment. Do not flash these
experimental DTBs. The next CI run must verify generation and compilation.

## Shared display rail definitions

Run 110 succeeded (build only). The generator now adds vendor-derived fixed
regulator definitions for GPIO35 (VCI) and GPIO90 (VDDIO), active high and
boot-on, for all five boards and both panel variants. The vendor VCI uses
start-delay-us; the generated node uses the upstream startup-delay-us spelling.
This is an explicit translation, not proof of equivalent vendor behavior.
No panel consumer has been connected to these rails yet: the upstream panel
binding and driver must be checked before wiring supplies. Do not flash.

### Panel supply audit

The build now inventories the resolved panel vddio, vddpos and vddneg
phandles in all ten experimental board/panel combinations. Reports are
under out/audit/panel-supplies in the test artifact. The vendor-derived
VCI and VDDIO fixed regulators are present but are not connected to the
upstream panel consumer. Do not equate these rails with the upstream
panel supplies without checking the vendor power sequence and schematic.
The upstream panel driver requests vddio, vddpos and vddneg; its existing
references are retained. A successful audit is not evidence of a bootable
or electrically validated display configuration. No flashable image is
produced by this workflow.

### Vendor panel power inventory

The workflow now reads the pinned vendor display power tables for Tianma
NT36672A and EBBG FT8719 and records their supply names, voltages, loads
and delay properties in out/audit/panel-power/vendor-panel-power.txt.
This is a source inventory, not an implementation of the vendor sequence.
The upstream panel drivers request vddio, vddpos and vddneg; the vendor
tables use vddio, lab and ibb. The existing upstream DTB references are
unchanged. The separate fixed VCI/VDDIO rails must not be substituted
without confirming their electrical role and sequencing. Panel power
sequencing and physical boot remain unverified.

### Structured panel power inventory

Run 50972258640 (#118) succeeded for the preceding inventory build.
The next build exports vendor-panel-power.json alongside the text report,
with ordered entries and numeric property cells for both vendor panels.
This is source data, not an implemented power sequence. EBBG has additional
post-on and pre-off delays compared with Tianma. The upstream panel drivers
and regulator providers still need review before any sequencing change.
No rail mapping, voltage, or boot packaging is changed. Do not flash.

### Panel regulator constraints follow-up

Runs #119 and #120 succeeded (build only). The next build expands each
compiled panel supply report with provider voltage/current constraints and
boot-on/always-on flags. Missing properties are reported, not inferred.
The upstream v6.18 EBBG and NT36672A drivers use regulator_bulk_enable;
this does not implement the vendor's per-entry post-on/pre-off delays.
Their supply names are vddio/vddpos/vddneg. Vendor tables use vddio/lab/ibb.
The existing mapping is unchanged; electrical equivalence and sequencing
are still unverified. No flashable image is produced.
