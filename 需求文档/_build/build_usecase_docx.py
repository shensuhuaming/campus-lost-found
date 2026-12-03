# -*- coding: utf-8 -*-
"""生成《用例描述》Word 版：按教材式二列用例描述表（三线表）排版。"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "文档说明", "用例描述.docx")

SONG = "宋体"
HEI = "黑体"
LATIN = "Times New Roman"
BODY_PT = 10.5


# ---------------------------------------------------------------- 基础工具
def style_run(run, cn=SONG, latin=LATIN, size=BODY_PT, bold=False):
    run.font.name = latin
    run.font.size = Pt(size)
    run.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), latin)
    rFonts.set(qn("w:hAnsi"), latin)
    rFonts.set(qn("w:eastAsia"), cn)
    rFonts.set(qn("w:cs"), latin)


def para_format(p, align=None, before=0, after=0, line=None, first_indent=None):
    pf = p.paragraph_format
    if align is not None:
        p.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line is not None:
        pf.line_spacing = line
    if first_indent is not None:
        pf.first_line_indent = first_indent


def add_par(doc_or_cell, text="", cn=SONG, latin=LATIN, size=BODY_PT, bold=False,
            align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=0, line=1.25,
            first_indent=None):
    p = doc_or_cell.add_paragraph()
    para_format(p, align=align, before=before, after=after, line=line,
                first_indent=first_indent)
    for i, seg in enumerate(text.split("\n")):
        if i:
            p.add_run().add_break()
        style_run(p.add_run(seg), cn=cn, latin=latin, size=size, bold=bold)
    return p


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


def set_table_borders(table, top_sz=12, bottom_sz=12, inside_sz=4,
                      color="000000", inside_color="A6A6A6"):
    tblPr = table._tbl.tblPr
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge, sz, col in (("top", top_sz, color), ("left", 0, color),
                          ("bottom", bottom_sz, color), ("right", 0, color),
                          ("insideH", inside_sz, inside_color),
                          ("insideV", 0, color)):
        if sz == 0:
            borders.append(_el("w:" + edge, val="none", sz=0, space=0))
        else:
            borders.append(_el("w:" + edge, val="single", sz=sz, space=0, color=col))
    tblPr.insert_element_before(
        borders, "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook",
        "w:tblCaption", "w:tblDescription")


def set_table_layout(table, total_w_twips):
    tblPr = table._tbl.tblPr
    old = tblPr.find(qn("w:tblW"))
    if old is not None:
        tblPr.remove(old)
    tblPr.insert_element_before(
        _el("w:tblW", w=total_w_twips, type="dxa"),
        "w:jc", "w:tblCellSpacing", "w:tblInd", "w:tblBorders", "w:shd",
        "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption",
        "w:tblDescription")
    old = tblPr.find(qn("w:tblLayout"))
    if old is not None:
        tblPr.remove(old)
    tblPr.insert_element_before(
        _el("w:tblLayout", type="fixed"),
        "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription")


def set_cell_margins(table, top=90, bottom=90, left=110, right=110):
    tblPr = table._tbl.tblPr
    old = tblPr.find(qn("w:tblCellMar"))
    if old is not None:
        tblPr.remove(old)
    mar = OxmlElement("w:tblCellMar")
    for name, val in (("top", top), ("left", left),
                      ("bottom", bottom), ("right", right)):
        mar.append(_el("w:" + name, w=val, type="dxa"))
    tblPr.insert_element_before(
        mar, "w:tblLook", "w:tblCaption", "w:tblDescription")


def set_cell_valign(cell, val="top"):
    tcPr = cell._tc.get_or_add_tcPr()
    old = tcPr.find(qn("w:vAlign"))
    if old is not None:
        tcPr.remove(old)
    tcPr.append(_el("w:vAlign", val=val))


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:cantSplit")) is None:
        trPr.insert_element_before(_el("w:cantSplit"),
                                   "w:trHeight", "w:tblHeader",
                                   "w:tblCellSpacing", "w:jc", "w:hidden")


def set_row_height(row, cm):
    trPr = row._tr.get_or_add_trPr()
    old = trPr.find(qn("w:trHeight"))
    if old is not None:
        trPr.remove(old)
    trPr.append(_el("w:trHeight", val=int(cm * 567), hRule="atLeast"))


def header_rule(table, row_idx=0, sz=8):
    """首行下方加粗横线，形成教材式表头。"""
    for cell in table.rows[row_idx].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcB = OxmlElement("w:tcBorders")
        tcB.append(_el("w:bottom", val="single", sz=sz, space=0, color="000000"))
        tcPr.append(tcB)


# ---------------------------------------------------------------- 数据
ROWS = [
    ("用例名称", "name"),
    ("用例概述", "overview"),
    ("参与者", "actor"),
    ("前置条件", "pre"),
    ("基本事件流", "main"),
    ("备选流和异常事件流", "alt"),
    ("后置条件", "post"),
    ("扩展点", "ext"),
    ("非功能需求", "nfr"),
    ("业务规则", "br"),
]

USE_CASES = [
    dict(
        no="UC-01", name="学生注册",
        overview="游客点击“注册”，填写学号、密码、昵称与联系方式，完成学生账号创建。",
        actor="游客",
        pre="无",
        main=["1. 游客进入注册页；",
              "2. 填写学号、密码、确认密码、昵称、联系方式；",
              "3. 提交注册表单；",
              "4. 系统校验通过，创建账号（密码 BCrypt 加密，角色为学生）；",
              "5. 提示“注册成功”并跳转登录页。",
              "[用例结束]"],
        alt=["2a. 学号已被注册：提示“该学号已注册”，返回步骤 2；",
             "2b. 两次密码不一致：提示后返回步骤 2；",
             "2c. 学号或联系方式格式不合法：提示后返回步骤 2；",
             "3a. 必填项为空：提示后返回步骤 2。",
             "[用例结束]"],
        post="user 表新增一条学生记录。",
        ext="无",
        nfr="NFR-02：密码 BCrypt 加密存储，注册信息做格式校验。",
        br="学号必填且唯一；密码长度 6～20 位；昵称必填；联系方式为手机号或 QQ/微信。",
        fr="FR-01"),
    dict(
        no="UC-02", name="登录/退出",
        overview="用户点击“登录”，以学号、密码登录系统；使用完毕后点击“退出”注销。",
        actor="学生、管理员",
        pre="已注册且账号未被禁用。",
        main=["1. 输入学号、密码并提交；",
              "2. 系统校验通过，签发 JWT 令牌；",
              "3. 学生进入首页，管理员进入管理后台首页；",
              "4. 用户点击“退出”，清除令牌返回登录页。",
              "[用例结束]"],
        alt=["2a. 学号不存在或密码错误：提示“学号或密码错误”，返回步骤 1；",
             "2b. 账号被禁用：提示“账号已被禁用，请联系管理员”，用例结束。",
             "[用例结束]"],
        post="客户端保存令牌，后续请求携带令牌；退出后本地令牌清除。",
        ext="无",
        nfr="NFR-02：JWT 鉴权，管理接口权限校验。",
        br="被禁用账号无法登录；令牌失效后需重新登录；登录后按角色进入不同首页。",
        fr="FR-02、FR-04"),
    dict(
        no="UC-03", name="浏览与检索信息",
        overview="用户进入首页，浏览已发布的物品信息，并按分类、类型或关键词检索所需信息。",
        actor="游客、学生、管理员",
        pre="无",
        main=["1. 系统展示已审核通过的物品列表（发布时间倒序，分页，每页 12 条）；",
              "2. 用户选择分类、类型筛选条件，列表即时刷新；",
              "3. 用户输入关键词搜索，系统对标题与描述模糊匹配并展示结果。",
              "[用例结束]"],
        alt=["3a. 无匹配结果：显示空状态提示，用户可修改关键词后重试。",
             "[用例结束]"],
        post="无",
        ext="无",
        nfr="NFR-01：常规查询响应不超过 2 秒；NFR-03：核心操作不超过 3 次点击。",
        br="仅展示审核通过的物品信息；分类共 6 类（证件、电子产品、钥匙、书籍、衣物、其他）；列表按发布时间倒序分页。",
        fr="FR-08、FR-09、FR-10"),
    dict(
        no="UC-04", name="查看信息详情",
        overview="用户点击列表中的某条信息，查看图文详情、联系方式、状态与留言区。",
        actor="游客、学生、管理员",
        pre="无",
        main=["1. 系统展示标题、图文、分类、时间地点、联系方式、状态、留言区；",
              "2. 用户可点击图片放大查看；",
              "3. 拾物信息处于“进行中”状态时展示“认领”按钮（需登录）。",
              "[用例结束]"],
        alt=["无。",
             "[用例结束]"],
        post="无",
        ext="无",
        nfr="NFR-01：详情页加载不超过 2 秒。",
        br="图片最多 3 张且按上传顺序展示；仅拾物信息可发起认领；游客点击“认领”先跳转登录页。",
        fr="FR-11"),
    dict(
        no="UC-05", name="发布失物信息",
        overview="学生点击“发布信息”，填写寻物或拾物信息并上传图片，提交后等待管理员审核。",
        actor="学生",
        pre="已登录。",
        main=["1. 选择类型（寻物/拾物），填写标题、分类、描述、时间地点、联系方式，上传图片（≤3 张，jpg/png，≤2MB）；",
              "2. 提交发布；",
              "3. 系统保存信息，审核状态置为“待审核”；",
              "4. 提示“发布成功，等待管理员审核”；",
              "5. 管理员审核通过后，系统向发布者发送站内消息，信息前台可见。",
              "[用例结束]"],
        alt=["1a. 图片超 3 张／格式非法／超 2MB：提示并阻止上传，返回步骤 1；",
             "2a. 必填项缺失或超长：提示后返回步骤 1；",
             "5a. 审核驳回：通知发布者驳回理由，信息不予展示。",
             "[用例结束]"],
        post="lost_item 表新增记录（审核状态 = 待审核）。",
        ext="包含「上传物品图片」（«include»，FR-07）。",
        nfr="NFR-02：图片类型与大小校验；NFR-03：发布操作不超过 3 次点击。",
        br="标题 ≤30 字；描述 ≤500 字；图片最多 3 张，jpg/png，单张 ≤2MB；新发布信息默认“待审核”，审核通过后前台可见。",
        fr="FR-05、FR-07、FR-17"),
    dict(
        no="UC-06", name="编辑/下架信息",
        overview="学生或管理员点击“编辑”或“下架”，修改信息内容或关闭信息。",
        actor="学生、管理员",
        pre="已登录；学生仅能操作本人发布的信息，管理员可操作任意信息。",
        main=["1. 学生修改信息内容并保存，或点击下架；",
              "2. 系统更新信息，或将状态置为“已关闭”并记录关闭理由；",
              "3. 管理员下架违规信息时填写理由并通知发布者。",
              "[用例结束]"],
        alt=["1a. 信息已完成/已关闭：不可再编辑，提示后结束；",
             "2a. 无权限（非本人且非管理员）：系统拒绝并提示。",
             "[用例结束]"],
        post="lost_item 表记录更新。",
        ext="无",
        nfr="NFR-02：权限校验，仅发布者本人或管理员可编辑、下架。",
        br="已完成/已关闭的信息不可编辑；关闭信息须填写 close_reason；下架后前台不再展示。",
        fr="FR-06、FR-15"),
    dict(
        no="UC-07", name="留言",
        overview="学生在物品详情页留言区提交留言，向发布者询问物品细节，发布者收到站内消息提醒。",
        actor="学生",
        pre="已登录。",
        main=["1. 输入留言内容并提交；",
              "2. 系统保存留言，并向信息发布者发送站内消息提醒；",
              "3. 留言展示在详情页。",
              "[用例结束]"],
        alt=["1a. 内容为空：提示后返回步骤 1；",
             "2a. 发布者或管理员删除不当留言。",
             "[用例结束]"],
        post="comment 表新增记录。",
        ext="无",
        nfr="NFR-02：留言内容做 XSS 过滤。",
        br="留言需登录；发布者与管理员可删除不当留言；留言触发站内消息提醒。",
        fr="FR-16、FR-17"),
    dict(
        no="UC-08", name="发起认领申请",
        overview="学生在拾物详情页点击“认领”，填写物品细节描述，提交认领申请等待核验。",
        actor="学生",
        pre="已登录；物品状态为“进行中”；申请者非物品发布者；未申请过该物品。",
        main=["1. 填写物品细节描述（颜色、品牌、内含物等）；",
              "2. 提交申请；",
              "3. 系统保存申请（状态 = 待核验），物品状态置为“处理中”；",
              "4. 系统通知物品发布者“有新的认领申请”。",
              "[用例结束]"],
        alt=["1a. 描述为空：提示后返回步骤 1；",
             "2a. 重复申请：提示“您已申请过该物品”，用例结束。",
             "[用例结束]"],
        post="claim 表新增记录，物品状态 = 处理中。",
        ext="无",
        nfr="NFR-02：认领申请需登录并校验申请人身份。",
        br="同一用户对同一物品仅可申请一次；物品细节描述必填且 ≤300 字；申请提交后物品进入“处理中”。",
        fr="FR-13"),
    dict(
        no="UC-09", name="信息审核",
        overview="管理员进入后台“待审核”列表，逐条查看信息并作出通过或驳回决定。",
        actor="管理员",
        pre="管理员已登录。",
        main=["1. 查看待审核信息详情；",
              "2. 点击“通过”，或点击“驳回”并填写理由；",
              "3. 系统更新审核状态，向发布者发送审核结果站内消息。",
              "[用例结束]"],
        alt=["无。",
             "[用例结束]"],
        post="lost_item 审核状态更新。",
        ext="无",
        nfr="NFR-02：管理接口权限校验，仅管理员可访问。",
        br="驳回必须填写理由；审核结果通过站内消息通知发布者；审核通过后信息前台可见。",
        fr="FR-18、FR-17"),
    dict(
        no="UC-10", name="认领核验",
        overview="管理员进入后台“认领核验”列表，判断申请人是否为真正失主并给出核验结果。",
        actor="管理员",
        pre="管理员已登录；存在待核验的认领申请。",
        main=["1. 查看认领申请与物品详情；",
              "2. 判断申请人是否为失主；",
              "3. 通过 → 物品状态置为“已归还”，该物品其余认领申请自动拒绝；拒绝 → 填写拒绝理由；",
              "4. 系统向申请人发送结果通知。",
              "[用例结束]"],
        alt=["无。",
             "[用例结束]"],
        post="claim 状态与 lost_item 状态更新。",
        ext="无",
        nfr="NFR-02：核验操作仅管理员可执行。",
        br="核验通过后该物品其余认领申请自动拒绝；拒绝须填写理由；结果通过站内消息通知申请人。",
        fr="FR-14"),
    dict(
        no="UC-11", name="分类管理",
        overview="管理员进入后台“分类管理”，新增、重命名、排序与删除物品分类。",
        actor="管理员",
        pre="管理员已登录。",
        main=["1. 新增分类、重命名分类、调整排序；",
              "2. 删除无物品的分类。",
              "[用例结束]"],
        alt=["2a. 分类下存在物品：禁止删除并提示。",
             "[用例结束]"],
        post="category 表更新。",
        ext="无",
        nfr="NFR-03：操作路径简洁，核心操作不超过 3 次点击。",
        br="分类名称不可重复；分类下存在物品时禁止删除；分类支持排序，前台按 sort 展示。",
        fr="FR-19"),
    dict(
        no="UC-12", name="用户管理",
        overview="管理员进入后台“用户管理”，查询用户并禁用或启用违规账号。",
        actor="管理员",
        pre="管理员已登录。",
        main=["1. 按学号/昵称查询用户；",
              "2. 禁用或启用违规账号。",
              "[用例结束]"],
        alt=["无。",
             "[用例结束]"],
        post="用户状态更新；被禁用账号无法登录。",
        ext="无",
        nfr="NFR-02：用户管理接口权限校验。",
        br="仅管理员可禁用/启用账号；被禁用账号无法登录；用户状态分正常、禁用两种。",
        fr="FR-04"),
    dict(
        no="UC-13", name="查看数据统计",
        overview="管理员进入后台首页，查看物品总量、分类占比、新增趋势与归还率等统计数据。",
        actor="管理员",
        pre="管理员已登录。",
        main=["1. 系统展示物品总量（分类型/状态）、分类占比饼图、近 30 天新增趋势折线图、归还率指标卡。",
              "[用例结束]"],
        alt=["无。",
             "[用例结束]"],
        post="无",
        ext="无",
        nfr="NFR-01：统计查询响应不超过 2 秒。",
        br="归还率 = 已归还物品数 ÷ 拾物招领信息总数；趋势统计范围为近 30 天；统计数据与数据库实际数据一致。",
        fr="FR-20"),
    dict(
        no="UC-14", name="查看站内消息",
        overview="用户点击导航栏消息图标，查看站内消息详情并标记已读。",
        actor="学生、管理员",
        pre="已登录。",
        main=["1. 系统展示消息列表（未读在前）；",
              "2. 用户点击某条消息查看详情并标记已读；",
              "3. 导航栏未读红点数更新。",
              "[用例结束]"],
        alt=["无。",
             "[用例结束]"],
        post="消息已读状态更新。",
        ext="无",
        nfr="NFR-01：消息列表加载不超过 2 秒。",
        br="消息分已读/未读；未读消息在导航栏显示红点数量；消息类型含审核结果、留言提醒、认领提醒与认领结果。",
        fr="FR-17"),
]


# ---------------------------------------------------------------- 文档骨架
doc = Document()

sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.5)
sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.5)
sec.header_distance = Cm(1.5)
sec.footer_distance = Cm(1.6)

normal = doc.styles["Normal"]
normal.font.name = LATIN
normal.font.size = Pt(BODY_PT)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

# 页脚页码
footer_p = sec.footer.paragraphs[0]
footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
para_format(footer_p, before=0, after=0, line=1.0)
r = footer_p.add_run()
fld1 = _el("w:fldChar", fldCharType="begin")
instr = OxmlElement("w:instrText")
instr.set(qn("xml:space"), "preserve")
instr.text = " PAGE "
fld2 = _el("w:fldChar", fldCharType="end")
r._r.append(fld1)
r._r.append(instr)
r._r.append(fld2)
style_run(r, size=9)

# 标题
add_par(doc, "校园失物招领系统 用例描述", cn=HEI, size=18, bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=6, line=1.2)
add_par(doc, "文档版本 V1.1　｜　编写日期 2026-11-12　｜　编写人 需求分析组",
        size=9, align=WD_ALIGN_PARAGRAPH.CENTER, before=0, after=14, line=1.2)

add_par(doc, "1  说明", cn=HEI, size=13, bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT, before=6, after=6, line=1.2)

NOTES = [
    "（1）每个用例按“用例名称、用例概述、参与者、前置条件、基本事件流、备选流和异常事件流、后置条件、扩展点、非功能需求、业务规则”十项组织为一张二列描述表，表题置于表格上方，编号为表 2-1～表 2-14。",
    "（2）原《用例描述》中的“触发条件”并入“用例概述”，作为该用例的触发与目标说明；“对应需求”统一汇总于第 3 章需求追踪表。",
    "（3）“扩展点”记录用例之间的包含（«include»）关系；“非功能需求”引用《需求规格说明书》第 4 章的 NFR 编号；“业务规则”取自 FR 描述中的输入约束与状态流转规则。",
    "（4）系统用例总览见《需求规格说明书》图 2-1，共 17 个用例；本文逐条描述其中 UC-01～UC-14。另有「上传物品图片」（被 UC-05 包含）、「个人信息」（对应个人中心）、「推进寻物状态」（对应状态流转）3 个用例不在下表单列。",
]
for n in NOTES:
    add_par(doc, n, size=BODY_PT, first_indent=Cm(0.74), before=0, after=3, line=1.5)

# ---------------------------------------------------------------- 修订记录
cap = add_par(doc, "表 1-1  修订记录", size=BODY_PT, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, before=14, after=5, line=1.2)
cap.paragraph_format.keep_with_next = True

REVS = [
    ("V1.1", "2026-11-26", "项目组", "对齐重绘后的图 2-1（17 个用例）：补充 «include» 与图中有、本文未单列的 3 个用例的对应关系"),
    ("V1.0", "2026-11-12", "需求分析组", "初稿"),
]
rev = doc.add_table(rows=len(REVS) + 1, cols=4)
rev.alignment = WD_TABLE_ALIGNMENT.CENTER
rev.autofit = False
set_table_layout(rev, int(16.0 * 567))
set_table_borders(rev)
set_cell_margins(rev, top=70, bottom=70)
rev_widths = (1.7, 2.7, 2.4, 9.2)
for j, w in enumerate(rev_widths):
    rev.columns[j].width = Cm(w)
rev_head = ("版本", "日期", "修订人", "说明")
for idx, row in enumerate(rev.rows):
    set_row_cant_split(row)
    set_row_height(row, 0.7)
    for j, cell in enumerate(row.cells):
        cell.width = Cm(rev_widths[j])
        set_cell_valign(cell, "center")
        p = cell.paragraphs[0]
        para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER if j != 3 else WD_ALIGN_PARAGRAPH.LEFT,
                    before=1, after=1, line=1.25)
        text = rev_head[j] if idx == 0 else REVS[idx - 1][j]
        style_run(p.add_run(text), size=BODY_PT, bold=(idx == 0))
header_rule(rev, 0)

h2 = add_par(doc, "2  用例描述", cn=HEI, size=13, bold=True,
             align=WD_ALIGN_PARAGRAPH.LEFT, before=0, after=8, line=1.2)
h2.paragraph_format.page_break_before = True

COL_LEFT = 2.9
COL_RIGHT = 13.1


def build_table(case, caption, new_page=False):
    cap = add_par(doc, caption, size=BODY_PT, bold=True,
                  align=WD_ALIGN_PARAGRAPH.CENTER, before=0 if new_page else 10,
                  after=5, line=1.2)
    cap.paragraph_format.keep_with_next = True
    cap.paragraph_format.page_break_before = new_page

    table = doc.add_table(rows=len(ROWS), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_layout(table, int(16.0 * 567))
    set_table_borders(table)
    set_cell_margins(table)
    table.columns[0].width = Cm(COL_LEFT)
    table.columns[1].width = Cm(COL_RIGHT)

    for idx, (label, key) in enumerate(ROWS):
        row = table.rows[idx]
        set_row_cant_split(row)
        set_row_height(row, 0.82)
        left, right = row.cells
        left.width = Cm(COL_LEFT)
        right.width = Cm(COL_RIGHT)
        for cell in (left, right):
            set_cell_valign(cell, "top")

        # 左列：项名
        lp = left.paragraphs[0]
        para_format(lp, align=WD_ALIGN_PARAGRAPH.CENTER, before=1, after=1, line=1.3)
        style_run(lp.add_run(label), size=BODY_PT, bold=False)

        # 右列：内容
        value = case[key]
        lines = value if isinstance(value, list) else [value]
        for i, text in enumerate(lines):
            p = right.paragraphs[0] if i == 0 else right.add_paragraph()
            para_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, before=1, after=1, line=1.3)
            style_run(p.add_run(text), size=BODY_PT,
                      bold=(i == 0 and key == "name"))

    header_rule(table, 0)
    return table


for i, case in enumerate(USE_CASES, start=1):
    build_table(case, "表 2-%d  %s %s用例描述" % (i, case["no"], case["name"]),
                new_page=(i > 1))

# ---------------------------------------------------------------- 需求追踪
h3 = add_par(doc, "3  用例与需求追踪关系", cn=HEI, size=13, bold=True,
             align=WD_ALIGN_PARAGRAPH.LEFT, before=0, after=8, line=1.2)
h3.paragraph_format.keep_with_next = True
h3.paragraph_format.page_break_before = True

cap = add_par(doc, "表 3-1  用例与需求追踪表", size=BODY_PT, bold=True,
              align=WD_ALIGN_PARAGRAPH.CENTER, before=6, after=4, line=1.2)
cap.paragraph_format.keep_with_next = True

trace = doc.add_table(rows=len(USE_CASES) + 1, cols=3)
trace.alignment = WD_TABLE_ALIGNMENT.CENTER
trace.autofit = False
set_table_layout(trace, int(16.0 * 567))
set_table_borders(trace)
set_cell_margins(trace)
widths = (2.6, 6.4, 7.0)
for j, w in enumerate(widths):
    trace.columns[j].width = Cm(w)

head = ["用例编号", "用例名称", "对应需求"]
for idx, row in enumerate(trace.rows):
    set_row_cant_split(row)
    set_row_height(row, 0.62)
    for j, cell in enumerate(row.cells):
        cell.width = Cm(widths[j])
        set_cell_valign(cell, "center")
        p = cell.paragraphs[0]
        if idx == 0:
            para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, before=1, after=1, line=1.15)
            style_run(p.add_run(head[j]), size=BODY_PT, bold=True)
        else:
            case = USE_CASES[idx - 1]
            text = [case["no"], case["name"], case["fr"]][j]
            para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, before=1, after=1, line=1.15)
            style_run(p.add_run(text), size=BODY_PT)

header_rule(trace, 0)
# 跨页时重复表头
_trPr = trace.rows[0]._tr.get_or_add_trPr()
_trPr.insert_element_before(_el("w:tblHeader"), "w:tblCellSpacing", "w:jc", "w:hidden")

add_par(doc, "注：需求编号对应《需求规格说明书》第 3 章功能需求。", size=9,
        align=WD_ALIGN_PARAGRAPH.LEFT, before=4, after=0, line=1.2)

doc.save(OUT)
print("saved:", OUT)
print("tables:", len(doc.tables))
