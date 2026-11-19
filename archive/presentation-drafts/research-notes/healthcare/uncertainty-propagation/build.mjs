import { FileBlob, PresentationFile } from "@oai/artifact-tool";

const SOURCE = "/Users/whytomato/Desktop/healthcare/output/uncertainty-propagation-healthcare.pptx";
const OUT = "/Users/whytomato/Desktop/healthcare/output/uncertainty-propagation-healthcare.pptx";
const W = 1280;
const H = 720;

const C = {
  ink: "#101828",
  muted: "#475467",
  faint: "#667085",
  line: "#D0D5DD",
  panel: "#F2F4F7",
  panel2: "#F8FAFC",
  blue: "#3D8DFF",
  cyan: "#6DCBF4",
  blueSoft: "#EAF3FF",
  cyanSoft: "#EAF9FE",
  red: "#D92D20",
  redSoft: "#FEF3F2",
  amber: "#F79009",
  amberSoft: "#FFFAEB",
  green: "#039855",
  greenSoft: "#ECFDF3",
  white: "#FFFFFF",
};

const FONT = "Arial";

const p = await PresentationFile.importPptx(await FileBlob.load(SOURCE));

function addText(slide, text, x, y, w, h, opts = {}) {
  const s = slide.shapes.add({
    geometry: "textbox",
    name: opts.name,
    position: { left: x, top: y, width: w, height: h },
  });
  s.text = text;
  s.text.style = {
    fontSize: opts.fontSize ?? 18,
    typeface: opts.typeface ?? FONT,
    bold: opts.bold ?? false,
    italic: opts.italic ?? false,
    color: opts.color ?? C.ink,
    alignment: opts.align ?? "left",
    verticalAlignment: opts.valign ?? "top",
    autoFit: opts.autoFit ?? "shrinkText",
    wrap: "square",
    lineSpacing: opts.lineSpacing ?? 1.0,
    insets: opts.insets ?? { top: 0, right: 0, bottom: 0, left: 0 },
  };
  return s;
}

function addBox(slide, text, x, y, w, h, opts = {}) {
  const s = slide.shapes.add({
    geometry: opts.geometry ?? "roundRect",
    name: opts.name,
    position: { left: x, top: y, width: w, height: h },
    fill: opts.fill ?? C.white,
    line: {
      style: opts.lineStyle ?? "solid",
      fill: opts.lineColor ?? C.line,
      width: opts.lineWidth ?? 1.25,
    },
    borderRadius: opts.radius ?? 10,
    shadow: opts.shadow ?? "shadow-none",
  });
  if (text !== undefined && text !== null) {
    s.text = text;
    s.text.style = {
      fontSize: opts.fontSize ?? 16,
      typeface: opts.typeface ?? FONT,
      bold: opts.bold ?? false,
      italic: opts.italic ?? false,
      color: opts.color ?? C.ink,
      alignment: opts.align ?? "center",
      verticalAlignment: opts.valign ?? "middle",
      autoFit: opts.autoFit ?? "shrinkText",
      wrap: "square",
      lineSpacing: opts.lineSpacing ?? 0.95,
      insets: opts.insets ?? { top: 7, right: 9, bottom: 7, left: 9 },
    };
  }
  return s;
}

function addPill(slide, text, x, y, w, opts = {}) {
  return addBox(slide, text, x, y, w, opts.h ?? 28, {
    fill: opts.fill ?? C.panel,
    lineColor: opts.lineColor ?? C.line,
    radius: 14,
    fontSize: opts.fontSize ?? 13,
    bold: opts.bold ?? true,
    color: opts.color ?? C.muted,
    insets: { top: 4, right: 8, bottom: 4, left: 8 },
  });
}

function connect(slide, from, to, opts = {}) {
  return slide.shapes.connect(from, to, {
    kind: opts.kind ?? "straight",
    fromSide: opts.fromSide,
    toSide: opts.toSide,
    line: {
      style: opts.dashed ? "dashed" : "solid",
      fill: opts.color ?? C.muted,
      width: opts.width ?? 1.7,
    },
    head: { type: "none" },
    tail: opts.noHead ? { type: "none" } : { type: "triangle", width: "sm", length: "sm" },
  });
}

function titleBand(slide, title, subtitle, page) {
  addText(slide, title, 42, 26, 1160, 48, { fontSize: 36, bold: true, color: C.ink, autoFit: "none" });
  addText(slide, subtitle, 42, 78, 1160, 30, { fontSize: 18, color: C.muted, autoFit: "none" });
  addText(slide, String(page).padStart(2, "0"), 1200, 32, 38, 22, { fontSize: 14, color: C.faint, align: "right" });
  const rule = slide.shapes.add({
    geometry: "line",
    position: { left: 42, top: 111, width: 1196, height: 0 },
    line: { style: "solid", fill: C.line, width: 1 },
  });
  rule.sendToBack();
}

function addOutcomeTag(slide, text, x, y, w, color, fill) {
  return addBox(slide, text, x, y, w, 31, {
    fill,
    lineColor: color,
    fontSize: 13,
    bold: true,
    color,
    radius: 7,
    insets: { top: 4, right: 5, bottom: 4, left: 5 },
  });
}

// Slide 1 — evidence from both papers
if (false) {
  const slide = p.slides.add();
  slide.background.fill = C.white;
  titleBand(
    slide,
    "两篇论文的共同模式：不确定性沿行为与状态分支传播",
    "正文案例 + Appendix 案例；状态机只负责表达“同一触发下可能到达不同目标状态”",
    1,
  );

  // Generic propagation grammar
  const gy = 130;
  const nodes = [
    addBox(slide, "不确定性来源\nIndeterminacySource", 56, gy, 205, 58, { fill: C.panel2, lineColor: C.muted, fontSize: 15, bold: true }),
    addBox(slide, "不确定行为\nAction / Occurrence", 299, gy, 185, 58, { fill: C.blueSoft, lineColor: C.blue, fontSize: 15, bold: true }),
    addBox(slide, "派生属性 / 信念\nAttribute / Belief", 522, gy, 196, 58, { fill: C.cyanSoft, lineColor: C.cyan, fontSize: 15, bold: true }),
    addBox(slide, "不确定决策\nDecision outcome", 756, gy, 185, 58, { fill: C.blueSoft, lineColor: C.blue, fontSize: 15, bold: true }),
    addBox(slide, "备选转移\nAlternative transitions", 979, gy, 245, 58, { fill: C.panel2, lineColor: C.muted, fontSize: 15, bold: true }),
  ];
  for (let i = 0; i < nodes.length - 1; i++) {
    connect(slide, nodes[i], nodes[i + 1], { fromSide: "right", toSide: "left", color: C.faint, width: 1.6 });
  }
  addText(slide, "depends on", 257, 146, 42, 18, { fontSize: 10, color: C.faint, align: "center" });
  addText(slide, "effect", 484, 146, 38, 18, { fontSize: 10, color: C.faint, align: "center" });
  addText(slide, "origin", 718, 146, 38, 18, { fontSize: 10, color: C.faint, align: "center" });
  addText(slide, "propagate", 938, 146, 44, 18, { fontSize: 9, color: C.faint, align: "center" });

  // 2x2 evidence field: flat regions, not cards.
  const colX = [56, 656];
  const rowY = [221, 401];
  const regionW = 568;
  const regionH = 154;
  for (const x of colX) {
    for (const y of rowY) {
      const sep = slide.shapes.add({
        geometry: "line",
        position: { left: x, top: y + regionH, width: regionW, height: 0 },
        line: { style: "solid", fill: C.line, width: 1 },
      });
      sep.sendToBack();
    }
  }

  // SafeHome
  addText(slide, "01  SafeHome · UncerTest 正文", colX[0], rowY[0], 360, 24, { fontSize: 17, bold: true, color: C.ink });
  addPill(slide, "按钮 Normal / Broken", colX[0], rowY[0] + 36, 146, { fill: C.panel2 });
  const shIdle = addBox(slide, "Idle", colX[0] + 168, rowY[0] + 36, 73, 34, { fill: C.white, lineColor: C.muted, fontSize: 14, bold: true, radius: 17 });
  const shEnable = addBox(slide, "EnableMonitoring", colX[0] + 271, rowY[0] + 36, 140, 34, { fill: C.blueSoft, lineColor: C.blue, fontSize: 13, bold: true, radius: 7 });
  const shMon = addOutcomeTag(slide, "Monitoring · 0.98", colX[0] + 428, rowY[0] + 21, 132, C.green, C.greenSoft);
  const shFail = addOutcomeTag(slide, "FailedToEnable · 0.02", colX[0] + 410, rowY[0] + 67, 150, C.red, C.redSoft);
  connect(slide, shIdle, shEnable, { fromSide: "right", toSide: "left", color: C.faint });
  connect(slide, shEnable, shMon, { fromSide: "right", toSide: "left", color: C.green });
  connect(slide, shEnable, shFail, { fromSide: "right", toSide: "left", color: C.red });
  addText(slide, "同一事件 EnableMonitoring 对应两条备选转移；来源状态可被测试 API 操控。", colX[0], rowY[0] + 112, regionW, 28, { fontSize: 14, color: C.muted });

  // Drone recovery
  addText(slide, "02  Drone Recovery · SysML v2 正文 Figure 5", colX[1], rowY[0], 520, 24, { fontSize: 17, bold: true, color: C.ink });
  const drS = addPill(slide, "Bay / Port", colX[1], rowY[0] + 41, 92, { fill: C.panel2 });
  const dr1 = addBox(slide, "ComputeRecovery\nU1", colX[1] + 113, rowY[0] + 31, 118, 52, { fill: C.blueSoft, lineColor: C.blue, fontSize: 13, bold: true });
  const dr2 = addBox(slide, "recoveryCapability\nU2", colX[1] + 253, rowY[0] + 31, 128, 52, { fill: C.cyanSoft, lineColor: C.cyan, fontSize: 13, bold: true });
  const dr3 = addBox(slide, "EvaluateRecovery\nU3", colX[1] + 403, rowY[0] + 31, 128, 52, { fill: C.blueSoft, lineColor: C.blue, fontSize: 13, bold: true });
  connect(slide, drS, dr1, { fromSide: "right", toSide: "left" });
  connect(slide, dr1, dr2, { fromSide: "right", toSide: "left" });
  connect(slide, dr2, dr3, { fromSide: "right", toSide: "left" });
  const drT = addOutcomeTag(slide, "true-ready → U4 Align & Track", colX[1] + 250, rowY[0] + 101, 190, C.green, C.greenSoft);
  const drF = addOutcomeTag(slide, "false-ready → U5 RecoveryFailed", colX[1] + 449, rowY[0] + 101, 119, C.red, C.redSoft);
  connect(slide, dr3, drT, { fromSide: "bottom", toSide: "top", kind: "elbow", color: C.green, width: 1.5 });
  connect(slide, dr3, drF, { fromSide: "bottom", toSide: "top", kind: "elbow", color: C.red, width: 1.5 });
  addText(slide, "来源 → 行为 → 属性 → 决策 → 状态转移，是你截图所示的完整传播路径。", colX[1], rowY[0] + 112, 238, 32, { fontSize: 13, color: C.muted });

  // ACC
  addText(slide, "03  Adaptive Cruise Control · Appendix A.1", colX[0], rowY[1], 440, 24, { fontSize: 17, bold: true, color: C.ink });
  const acS = addPill(slide, "RadarNotBlocked / RadarBlocked", colX[0], rowY[1] + 38, 205, { fill: C.panel2, fontSize: 12 });
  const acP = addBox(slide, "PerceptionSignal", colX[0] + 230, rowY[1] + 35, 133, 38, { fill: C.blueSoft, lineColor: C.blue, fontSize: 13, bold: true });
  const acT = addOutcomeTag(slide, "startDeciding", colX[0] + 389, rowY[1] + 20, 128, C.green, C.greenSoft);
  const acF = addOutcomeTag(slide, "failToStartDeciding", colX[0] + 389, rowY[1] + 67, 156, C.red, C.redSoft);
  connect(slide, acS, acP, { fromSide: "right", toSide: "left" });
  connect(slide, acP, acT, { fromSide: "right", toSide: "left", color: C.green });
  connect(slide, acP, acF, { fromSide: "right", toSide: "left", color: C.red });
  addText(slide, "感知层的不确定性进入决策状态机，影响是否从 WaitingForPerception 进入 Deciding。", colX[0], rowY[1] + 112, regionW, 30, { fontSize: 14, color: C.muted });

  // Interaction sequencing
  addText(slide, "04  Interaction Sequencing · Appendix A.2", colX[1], rowY[1], 470, 24, { fontSize: 17, bold: true, color: C.ink });
  const isS = addPill(slide, "Pub/Sub Port operational?", colX[1], rowY[1] + 39, 166, { fill: C.panel2, fontSize: 12 });
  const is1 = addBox(slide, "Producer Publish", colX[1] + 187, rowY[1] + 34, 112, 42, { fill: C.blueSoft, lineColor: C.blue, fontSize: 13, bold: true });
  const is2 = addBox(slide, "Server Delivering\ntransition", colX[1] + 322, rowY[1] + 29, 113, 52, { fill: C.cyanSoft, lineColor: C.cyan, fontSize: 12, bold: true });
  const is3 = addBox(slide, "Consumer Delivery", colX[1] + 458, rowY[1] + 34, 110, 42, { fill: C.blueSoft, lineColor: C.blue, fontSize: 12, bold: true });
  connect(slide, isS, is1, { fromSide: "right", toSide: "left" });
  connect(slide, is1, is2, { fromSide: "right", toSide: "left" });
  connect(slide, is2, is3, { fromSide: "right", toSide: "left" });
  addText(slide, "不确定性跨 Producer → Server → Consumer 两级传播，说明传播链可以跨组件边界。", colX[1], rowY[1] + 112, regionW, 30, { fontSize: 14, color: C.muted });

  // Fifth example / structural complement
  addBox(slide, "05  VFEA · Appendix A.3", 56, 586, 170, 31, { fill: C.amberSoft, lineColor: C.amber, fontSize: 13, bold: true, color: "#B54708", radius: 6 });
  addText(slide, "wheelDiameter（测量误差 1.5%） → 区间属性 → fuel-economy constraint；这是“来源→属性→分析结果”的结构/测量型补充，不是状态机转移。", 244, 587, 980, 30, { fontSize: 14, color: C.muted, valign: "middle" });
  addText(slide, "结论：Agent 不是不确定性本体；不确定性附着在 Agent 的 action、输出 attribute，以及由其决策触发的 transition 上。", 56, 642, 1168, 31, { fontSize: 17, bold: true, color: C.blue, align: "center", valign: "middle" });

  slide.speakerNotes.textFrame.setText(`
[Sources]
- /Users/whytomato/Desktop/论文/uncertest_jss_full.pdf, SafeHome running example and belief state-machine semantics in the main body.
- /Users/whytomato/Desktop/论文/Uncertainty_Modeling_for_SysML_v2(1).pdf, Figure 5 drone-recovery propagation path in the main body.
- /Users/whytomato/Desktop/论文/Uncertainty_Modeling_for_SysML_v2(1).pdf, Appendix A.1 Adaptive Cruise Control.
- /Users/whytomato/Desktop/论文/Uncertainty_Modeling_for_SysML_v2(1).pdf, Appendix A.2 Interaction Sequencing.
- /Users/whytomato/Desktop/论文/Uncertainty_Modeling_for_SysML_v2(1).pdf, Appendix A.3 Virtual Fuel Economy Analysis.
[/Sources]
  `.trim());
}

// Slide 1 — repository-native uncertainty propagation paths
if (false) {
  const slide = p.slides.getItem(0);
  slide.shapes.deleteAll();
  slide.speakerNotes.clear();
  slide.background.fill = C.white;
  titleBand(
    slide,
    "系统中的不确定性已经沿多条 Agent 链路传播",
    "四条代码路径总览；第 2 页展开急诊资源就绪度的完整传播图",
    1,
  );

  addText(slide, "场景", 48, 123, 170, 24, { fontSize: 14, bold: true, color: C.faint });
  addText(slide, "«IndeterminacySource»", 240, 123, 210, 24, { fontSize: 14, bold: true, color: C.faint, align: "center" });
  addText(slide, "Agent action", 485, 123, 190, 24, { fontSize: 14, bold: true, color: C.faint, align: "center" });
  addText(slide, "uncertain attribute / decision", 710, 123, 215, 24, { fontSize: 14, bold: true, color: C.faint, align: "center" });
  addText(slide, "alternative transitions", 960, 123, 270, 24, { fontSize: 14, bold: true, color: C.faint, align: "center" });

  function addLane(y, number, title, source, action, attribute, transitions, gapText, accent = C.blue) {
    addText(slide, `${number}\n${title}`, 48, y + 7, 170, 52, { fontSize: 17, bold: true, color: C.ink, valign: "middle" });
    const sourceNode = addBox(slide, source, 240, y, 210, 58, { fill: C.panel2, lineColor: C.muted, fontSize: 14, bold: true });
    const actionNode = addBox(slide, action, 485, y, 190, 58, { fill: C.blueSoft, lineColor: C.blue, fontSize: 14, bold: true });
    const attributeNode = addBox(slide, attribute, 710, y, 215, 58, { fill: C.cyanSoft, lineColor: C.cyan, fontSize: 14, bold: true });
    const transitionNode = addBox(slide, transitions, 960, y, 270, 58, { fill: C.white, lineColor: accent, fontSize: 14, bold: true, color: accent });
    connect(slide, sourceNode, actionNode, { fromSide: "right", toSide: "left", color: C.faint, width: 1.6 });
    connect(slide, actionNode, attributeNode, { fromSide: "right", toSide: "left", color: C.blue, width: 1.8 });
    connect(slide, attributeNode, transitionNode, { fromSide: "right", toSide: "left", color: accent, width: 1.8 });
    addText(slide, `当前缺口：${gapText}`, 240, y + 67, 990, 24, { fontSize: 13, color: C.red, bold: true });
    const sep = slide.shapes.add({ geometry: "line", position: { left: 48, top: y + 98, width: 1182, height: 0 }, line: { style: "solid", fill: C.line, width: 1 } });
    sep.sendToBack();
  }

  addLane(
    154,
    "01",
    "分诊与科室路由",
    "case_text\n遗漏 / 歧义 / 否定表达",
    "TriageNurseAgent\nassess_patient_encounter",
    "urgency_level\n{high, standard}",
    "DepartmentRouter\n→ Emergency / GP / Specialty",
    "只有二值 urgency，confidence 固定为 0.8，没有 unknown / ambiguous 分支。",
    C.green,
  );

  addLane(
    277,
    "02",
    "专科选择与检查复核",
    "case_text specialty keywords\nselected_specialties",
    "SpecialistRouter +\nDiagnosticOrderAgent",
    "orders / priority\nlab + imaging findings",
    "OrderingClinicianReview\n→ human review → pharmacy",
    "AI consultation 与 fetch tool 状态均被记录，但没有进入专科选择或解释判断。",
    C.amber,
  );

  addLane(
    400,
    "03",
    "药物安全与用药计划",
    "PatientHistoryLookup\n{ready, needs_data, unavailable}",
    "PharmacySafetyAgent\ninteraction screening",
    "allergies / medications\nrequires_allergy_check",
    "MedicationPlanAgent\n→ pharmacist review / ready",
    "unavailable 返回空病史，且 requires_allergy_check 恒为 True：ready 分支不可达。",
    C.red,
  );

  addLane(
    523,
    "04",
    "处置与入院协调",
    "triage urgency + bed status\ncare coordination status",
    "DispositionCoordinator +\nAdmissionCoordinator",
    "disposition / pathway\nservice result stored in data",
    "→ emergency observation\n→ outpatient follow-up",
    "入院路径仍只由 urgency 决定，bed availability 与协调服务状态没有改变转移。",
    C.muted,
  );

  addText(slide, "05  急诊资源就绪度：来源、Agent 行为、属性与四条备选转移在下一页完整展开。", 48, 651, 1182, 30, { fontSize: 17, bold: true, color: C.blue, align: "center", valign: "middle" });

  slide.speakerNotes.textFrame.setText(`
[Sources]
- /Users/whytomato/Desktop/healthcare/app/policies/clinical_policy.py, keyword and negation-based triage and specialty selection.
- /Users/whytomato/Desktop/healthcare/app/agents/triage.py, binary urgency output and fixed confidence 0.8.
- /Users/whytomato/Desktop/healthcare/app/agents/department_router.py, urgency-driven department handoff.
- /Users/whytomato/Desktop/healthcare/app/agents/diagnostics.py, diagnostic order, lab/imaging interpretation, and ordering clinician review.
- /Users/whytomato/Desktop/healthcare/app/tools/patient_history_lookup.py, ready/needs_data/unavailable history states.
- /Users/whytomato/Desktop/healthcare/app/agents/pharmacy.py and app/agents/medication.py, medication safety and pharmacist-review path.
- /Users/whytomato/Desktop/healthcare/app/agents/disposition.py and app/agents/admission.py, urgency-driven disposition/admission paths and stored tool results.
[/Sources]
  `.trim());
}

// Slide 1 — two standalone example diagrams
{
  const slide = p.slides.getItem(0);
  slide.shapes.deleteAll();
  slide.speakerNotes.clear();
  slide.background.fill = C.white;
  titleBand(
    slide,
    "两个独立例子：分诊路由与药物安全",
    "每个例子都是完整的 来源 → Agent action → 属性 → 决策 → 状态转移",
    1,
  );

  const divider = slide.shapes.add({
    geometry: "line",
    position: { left: 640, top: 124, width: 0, height: 552 },
    line: { style: "solid", fill: C.line, width: 1 },
  });
  divider.sendToBack();

  function addExampleDiagram(cfg) {
    const x = cfg.x;
    addText(slide, cfg.label, x, 126, 540, 30, { fontSize: 24, bold: true, color: C.ink, align: "center" });

    const source = addBox(slide, cfg.source, x + 34, 172, 472, 68, {
      fill: C.panel2,
      lineColor: C.muted,
      fontSize: 16,
      lineWidth: 1.5,
    });
    source.text.get("«IndeterminacySource»").bold = true;

    const action = addBox(slide, cfg.action, x + 78, 274, 384, 66, {
      fill: C.blueSoft,
      lineColor: C.blue,
      fontSize: 15,
      lineWidth: 1.7,
    });
    action.text.get(cfg.actionBold).bold = true;

    const attribute = addBox(slide, cfg.attribute, x + 78, 375, 384, 72, {
      fill: C.cyanSoft,
      lineColor: C.cyan,
      fontSize: 15,
      lineWidth: 1.7,
    });
    attribute.text.get(cfg.attributeBold).bold = true;

    const decision = addBox(slide, cfg.decision, x + 48, 483, 444, 75, {
      fill: C.blueSoft,
      lineColor: C.blue,
      fontSize: 15,
      lineWidth: 1.8,
    });
    decision.text.get(cfg.decisionBold).bold = true;

    connect(slide, source, action, { fromSide: "bottom", toSide: "top", color: C.faint, width: 1.6 });
    connect(slide, action, attribute, { fromSide: "bottom", toSide: "top", color: C.blue, width: 1.8 });
    connect(slide, attribute, decision, { fromSide: "bottom", toSide: "top", color: C.blue, width: 1.8 });
    addText(slide, "depends on", x + 12, 249, 78, 18, { fontSize: 11, color: C.faint, align: "center" });
    addText(slide, "propagates to", x + 10, 350, 88, 18, { fontSize: 11, color: C.blue, bold: true, align: "center" });
    addText(slide, "origin", x + 16, 458, 72, 18, { fontSize: 11, color: C.blue, bold: true, align: "center" });

    const branchX = [x + 6, x + 190, x + 374];
    const branchColors = [C.green, C.amber, C.muted];
    const branchFills = [C.greenSoft, C.amberSoft, C.panel2];
    const branches = cfg.branches.map((text, index) =>
      addBox(slide, text, branchX[index], 603, 166, 62, {
        fill: branchFills[index],
        lineColor: branchColors[index],
        color: branchColors[index],
        fontSize: 13,
        bold: true,
        lineWidth: 1.4,
      }),
    );
    for (let i = 0; i < branches.length; i++) {
      connect(slide, decision, branches[i], { fromSide: "bottom", toSide: "top", kind: "elbow", color: branchColors[i], width: 1.6 });
    }

    addText(slide, cfg.gap, x + 6, 674, 534, 22, { fontSize: 13, bold: true, color: C.red, align: "center" });
  }

  addExampleDiagram({
    x: 48,
    label: "例子 1｜分诊不确定性传播",
    source: "«IndeterminacySource»\npart caseTextEvidence\n{complete, ambiguous, missing}",
    action: "«Uncertainty<con, epi>»\naction AssessTriage  [T1]\nowned by part triageNurseAgent",
    actionBold: "action AssessTriage",
    attribute: "«Uncertainty<con, epi>»\nattribute urgencyLevel  [T2]\n{high, standard, unknown}",
    attributeBold: "attribute urgencyLevel",
    decision: "«Uncertainty<ocr, subj>»\naction RouteDepartment  [T3]\nbased on uncertain urgencyLevel T2",
    decisionBold: "action RouteDepartment",
    branches: [
      "high [T4]\n→ EmergencyPhysician",
      "standard [T5]\n→ GP / Specialty",
      "unknown [T6]\n→ HumanTriageReview",
    ],
    gap: "当前代码仅有 high / standard；confidence 固定为 0.8。",
  });

  addExampleDiagram({
    x: 692,
    label: "例子 2｜药物安全不确定性传播",
    source: "«IndeterminacySource»\npart patientHistoryService\n{ready, needs_data, unavailable}",
    action: "«Uncertainty<con, epi>»\naction ReviewMedicationSafety  [M1]\nowned by part pharmacySafetyAgent",
    actionBold: "action ReviewMedicationSafety",
    attribute: "«Uncertainty<con, epi>»\nattribute allergyEvidence  [M2]\n{verified-safe, warning, unknown}",
    attributeBold: "attribute allergyEvidence",
    decision: "«Uncertainty<ocr, subj>»\naction BuildMedicationPlan  [M3]\nbased on uncertain allergyEvidence M2",
    decisionBold: "action BuildMedicationPlan",
    branches: [
      "verified-safe [M4]\n→ MedicationReady",
      "warning [M5]\n→ PharmacistReview",
      "unknown [M6]\n→ HistoryRecheck",
    ],
    gap: "当前 unavailable 会变成空病史；requires_allergy_check 恒为 True。",
  });

  slide.speakerNotes.textFrame.setText(`
[Sources]
- /Users/whytomato/Desktop/healthcare/app/policies/clinical_policy.py, triage assessment from case text and red-flag matching.
- /Users/whytomato/Desktop/healthcare/app/agents/triage.py, binary urgency and fixed confidence 0.8.
- /Users/whytomato/Desktop/healthcare/app/agents/department_router.py, emergency versus GP/specialty routing.
- /Users/whytomato/Desktop/healthcare/app/tools/patient_history_lookup.py, ready/needs_data/unavailable patient-history states.
- /Users/whytomato/Desktop/healthcare/app/agents/pharmacy.py, history-derived allergy and medication evidence.
- /Users/whytomato/Desktop/healthcare/app/agents/medication.py, pharmacist-review decision and unreachable ready branch under the current always-true allergy-check flag.
[/Sources]
  `.trim());
}

// Slide 2 — repo-specific propagation path and uncertainty loss
{
  const slide = p.slides.getItem(1);
  slide.shapes.deleteAll();
  slide.speakerNotes.clear();
  slide.background.fill = C.white;
  titleBand(
    slide,
    "完整示例：急诊资源就绪度影响下游状态转移",
    "实线为建议的显式传播；红色虚线为当前实现中的语义丢失点（现状与建议严格区分）",
    2,
  );

  const src = addBox(
    slide,
    "«IndeterminacySource»\npart resourceService, practitionerService, serviceConnection\n«IndeterminacySpecification»  constraint ready, partial, unavailable, unknown",
    74,
    130,
    1132,
    76,
    { fill: C.panel2, lineColor: C.muted, fontSize: 17, bold: false, align: "center", lineWidth: 1.5 },
  );
  src.text.get("«IndeterminacySource»").bold = true;
  src.text.get("«IndeterminacySpecification»").bold = true;

  const u1 = addBox(
    slide,
    "«Uncertainty<con, epi, obj>»\naction ComputeEmergencyReadiness   [U1]\nowned by part emergencyPhysicianAgent",
    100,
    255,
    465,
    82,
    { fill: C.blueSoft, lineColor: C.blue, fontSize: 16, lineWidth: 1.7 },
  );
  u1.text.get("action ComputeEmergencyReadiness").bold = true;

  const u2 = addBox(
    slide,
    "«Uncertainty<con, epi, obj>»\nattribute emergencyReadiness   [U2]\n{verified-ready, partial, unavailable, unknown}\ncomputed by uncertain U1",
    715,
    245,
    465,
    102,
    { fill: C.cyanSoft, lineColor: C.cyan, fontSize: 16, lineWidth: 1.7 },
  );
  u2.text.get("attribute emergencyReadiness").bold = true;

  connect(slide, src, u1, { fromSide: "bottom", toSide: "top", kind: "elbow", color: C.faint, width: 1.8 });
  connect(slide, u1, u2, { fromSide: "right", toSide: "left", color: C.blue, width: 2.2 });
  addText(slide, "depends on", 123, 216, 110, 20, { fontSize: 12, color: C.faint, align: "center" });
  addText(slide, "propagates to", 580, 280, 122, 22, { fontSize: 13, color: C.blue, bold: true, align: "center" });

  const loss = addBox(slide, "", 74, 389, 468, 125, { fill: C.redSoft, lineColor: C.red, lineStyle: "dashed", lineWidth: 1.8, radius: 9 });
  addText(slide, "当前代码：不确定性在 Agent 决策层被压平", 94, 405, 430, 24, { fontSize: 17, bold: true, color: C.red });
  addText(slide, "Tool: ready / partial / unavailable / fallback_*\nEmergencyPhysicianAgent: emergency_resource_readiness = \"confirmed\"\nDispositionCoordinatorAgent: 只读取 triage urgency", 94, 440, 425, 58, { fontSize: 14, color: C.muted, lineSpacing: 0.95 });
  connect(slide, u2, loss, { fromSide: "bottom", toSide: "top", kind: "elbow", color: C.red, width: 1.9, dashed: true });
  addText(slide, "语义丢失", 548, 365, 88, 21, { fontSize: 13, bold: true, color: C.red, align: "center" });

  const u3 = addBox(
    slide,
    "«Uncertainty<ocr, epi, subj>»\naction EvaluateDisposition   [U3]\ndecision based on uncertain emergencyReadiness U2\n{verified-ready; partial; unavailable; unknown}",
    650,
    389,
    556,
    125,
    { fill: C.blueSoft, lineColor: C.blue, fontSize: 16, lineWidth: 1.9 },
  );
  u3.text.get("action EvaluateDisposition").bold = true;
  connect(slide, u2, u3, { fromSide: "bottom", toSide: "top", kind: "elbow", color: C.blue, width: 2.2 });
  addText(slide, "origin / propagates to", 824, 357, 212, 21, { fontSize: 13, bold: true, color: C.blue, align: "center" });

  const transitions = [
    addBox(slide, "«Uncertainty<ocr>»\ntransition verified-ready [U4]\nemergencyAssessment → clinicianReview", 54, 588, 274, 75, { fill: C.greenSoft, lineColor: C.green, fontSize: 14 }),
    addBox(slide, "«Uncertainty<ocr>»\ntransition partial [U5]\nemergencyAssessment → humanReview", 353, 588, 274, 75, { fill: C.amberSoft, lineColor: C.amber, fontSize: 14 }),
    addBox(slide, "«Uncertainty<ocr>»\ntransition unavailable [U6]\nemergencyAssessment → resourceEscalation", 652, 588, 274, 75, { fill: C.redSoft, lineColor: C.red, fontSize: 14 }),
    addBox(slide, "«Uncertainty<ocr>»\ntransition unknown [U7]\nemergencyAssessment → authoritativeRecheck", 951, 588, 274, 75, { fill: C.panel2, lineColor: C.muted, fontSize: 14 }),
  ];
  const branchColors = [C.green, C.amber, C.red, C.muted];
  for (let i = 0; i < transitions.length; i++) {
    connect(slide, u3, transitions[i], { fromSide: "bottom", toSide: "top", kind: "elbow", color: branchColors[i], width: 1.8 });
  }
  addText(slide, "建议：fallback_ready / fallback_assigned 应映射为 unknown，而不是 verified-ready；否则无法保留来源与备选转移。", 64, 675, 1148, 24, { fontSize: 15, bold: true, color: C.ink, align: "center" });

  slide.speakerNotes.textFrame.setText(`
[Sources]
- /Users/whytomato/Desktop/healthcare/backend/resource-service/src/main/kotlin/com/example/healthcare/resource/service/ResourceReservationService.kt, reservation status ready/partial/unavailable around lines 92-95.
- /Users/whytomato/Desktop/healthcare/backend/practitioner-service/src/main/kotlin/com/example/healthcare/practitioner/service/PractitionerAssignmentService.kt, assignment status assigned/partial/unavailable around lines 83-87.
- /Users/whytomato/Desktop/healthcare/app/tools/emergency_operations.py, service-result and fallback readiness payload handling around line 388 onward.
- /Users/whytomato/Desktop/healthcare/app/agents/emergency.py, emergency_resource_readiness hard-coded to confirmed around line 175.
- /Users/whytomato/Desktop/healthcare/app/agents/disposition.py, disposition decision based on triage urgency around line 21.
- /Users/whytomato/Desktop/healthcare/app/workflows/hospital.py, timeline event emergency_resource_readiness_confirmed around lines 674-683.
[/Sources]
  `.trim());
}

const pptx = await PresentationFile.exportPptx(p);
await pptx.save(OUT);
console.log(OUT);
