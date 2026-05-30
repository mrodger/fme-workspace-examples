#!/usr/bin/env python3
"""Generate V2 FMW files matching Workbench-saved format exactly.

Fixes vs previous version:
- FEAT_LINK: SOURCE_NODE/TARGET_NODE (not SOURCE/DESTINATION), port desc = just name
- TRANSFORMER: flat <XFORM_PARM> elements (not wrapped in <XFORM_PARMS>)
- FEATURE_TYPE: IS_SOURCE, NODE_NAME, FEAT_GEOMTYPE, KEYWORD, <FEAT_ATTRIBUTE>
- DATASETS: proper <DATASET> entries per writer
- DOC_TOP_LEFT/DOC_EXTENTS: WORKSPACE attributes (not child elements)
- Section order matches Workbench: DATASETS → FEATURE_TYPES → TRANSFORMERS → FEAT_LINKS
"""

import os

WBDIR = "/home/marcus/vault/fme/workspaces"
BUILD = "26124"

NULL_GEOM_XML = (
    '&lt;?xml version=&quot;1.0&quot; encoding=&quot;US_ASCII&quot; '
    'standalone=&quot;no&quot; ?&gt;&lt;geometry dimension=&quot;2&quot;'
    '&gt;&lt;null/&gt;&lt;/geometry&gt;'
)
NULL_GEOM_FML = (
    '<lt>?xml<space>version=<quote>1.0<quote><space>encoding=<quote>US_ASCII<quote>'
    '<space>standalone=<quote>no<quote><space>?<gt><lt>geometry<space>dimension=<quote>'
    '2<quote><gt><lt>null/<gt><lt>/geometry<gt>'
)
LINK_COLOUR = "0.4,0.6,0.9,1"

# ── helpers ───────────────────────────────────────────────────────────────────

def workspace_open(title, desc, doc_tl, doc_ext):
    tx, ty = doc_tl
    ex, ey = doc_ext
    return (
        '#! <?xml version="1.0" encoding="UTF-8" ?>\n'
        '#! <WORKSPACE\n'
        f'#!   ARCGIS_COMPATIBILITY="ARCGIS_AUTO"\n'
        f'#!   CATEGORY=""\n'
        f'#!   DESCRIPTION="{desc}"\n'
        f'#!   DOC_EXTENTS="{ex} {ey}"\n'
        f'#!   DOC_TOP_LEFT="{tx} {ty}"\n'
        f'#!   EXPLICIT_BOOKMARK_ORDER="false"\n'
        f'#!   FME_BUILD_NUM="{BUILD}"\n'
        f'#!   LAST_SAVE_DATE=""\n'
        f'#!   MULTI_WRITER_DATASET_ORDER="BY_ID"\n'
        f'#!   SHOW_ANNOTATIONS="true"\n'
        f'#!   SHOW_INFO_NODES="true"\n'
        f'#!   TITLE="{title}"\n'
        f'#!   VIEW_POSITION="0 0"\n'
        f'#!   WORKSPACE_VERSION="1"\n'
        f'#!   ZOOM_SCALE="100"\n'
        '#! >'
    )

def workspace_close():
    return "#! </WORKSPACE>"

def csv_dataset(keyword, macro_var):
    return (
        f'#! <DATASET\n'
        f'#!   IS_SOURCE="false"\n'
        f'#!   ROLE="WRITER"\n'
        f'#!   FORMAT="CSV"\n'
        f'#!   DATASET="$({macro_var})"\n'
        f'#!   KEYWORD="{keyword}"\n'
        f'#!   MULTI_GEOM_ALLOWED="true"\n'
        f'#!   ATTR_MAX_LENGTH="0"\n'
        f'#!   ATTR_CASE="ANY"\n'
        f'#!   ALLOWED_FEAT_TYPES=""\n'
        f'#!   WRITE_DEFS="false"\n'
        f'#!   DEFLINE_TEMPLATE=""\n'
        f'#!   DEFLINE_ATTRS="true"\n'
        f'#!   EXPOSABLE_ATTRS=""\n'
        f'#!   DEFLINE_PARMS=""\n'
        f'#!   ATTR_INDEX_TYPES=""\n'
        f'#!   ATTR_NAME_INVALID_CHARS="*{{}}$&quot;"\n'
        f'#!   SUPPORTS_FEATURE_TYPE_FANOUT="true"\n'
        f'#!   ENABLED="true"\n'
        f'#!   DYNAMIC_FEATURE_TYPES_LIST_ON_MERGE="true"\n'
        f'#!   DATASET_TYPE="DIRECTORY"\n'
        f'#!   FTTR_TYPE=""\n'
        f'#!   GENERATE_FME_BUILD_NUM="{BUILD}"\n'
        f'#!   COORDSYS=""\n'
        f'#!   FANOUT_EXPRESSION="&lt;Unused&gt;"\n'
        f'#!   FANOUT_GROUP="NO"\n'
        f'#! />'
    )

def textline_dataset(keyword, macro_var):
    return (
        f'#! <DATASET\n'
        f'#!   IS_SOURCE="false"\n'
        f'#!   ROLE="WRITER"\n'
        f'#!   FORMAT="TEXTLINE"\n'
        f'#!   DATASET="$({macro_var})"\n'
        f'#!   KEYWORD="{keyword}"\n'
        f'#!   MULTI_GEOM_ALLOWED="false"\n'
        f'#!   ATTR_MAX_LENGTH="0"\n'
        f'#!   ALLOWED_FEAT_TYPES=""\n'
        f'#!   WRITE_DEFS="false"\n'
        f'#!   ENABLED="true"\n'
        f'#!   GENERATE_FME_BUILD_NUM="{BUILD}"\n'
        f'#!   COORDSYS=""\n'
        f'#!   FANOUT_EXPRESSION="&lt;Unused&gt;"\n'
        f'#!   FANOUT_GROUP="NO"\n'
        f'#! />'
    )

def feature_type_node(ident, ft_name, x, y, w, h, order, keyword, attrs=None):
    """Output feature-type node (writer side)."""
    attr_xml = ""
    if attrs:
        for aname, atype in attrs:
            attr_xml += f'\n#!     <FEAT_ATTRIBUTE ATTR_NAME="{aname}" ATTR_TYPE="{atype}" ATTR_HAS_PORT="true" ATTR_VALUE=""/>'
    return (
        f'#! <FEATURE_TYPE\n'
        f'#!   IS_SOURCE="false"\n'
        f'#!   NODE_NAME="{ft_name}"\n'
        f'#!   FEATURE_TYPE_NAME="{ft_name}"\n'
        f'#!   FEATURE_TYPE_NAME_QUALIFIER=""\n'
        f'#!   IS_EDITABLE="true"\n'
        f'#!   IDENTIFIER="{ident}"\n'
        f'#!   FEAT_GEOMTYPE="fme_no_geom"\n'
        f'#!   POSITION="{x} {y}"\n'
        f'#!   BOUNDING_RECT="{x} {y} {w} {h}"\n'
        f'#!   ORDER="{order}"\n'
        f'#!   COLLAPSED="false"\n'
        f'#!   KEYWORD="{keyword}"\n'
        f'#!   PARMS_EDITED="true"\n'
        f'#!   ENABLED="true"\n'
        f'#! >{attr_xml}\n'
        f'#! </FEATURE_TYPE>'
    )

def transformer_node(ident, typ, version, name, x, y, w, h, order, parms=None):
    """Single transformer. parms = list of (key, val) — XFORMER_NAME auto-added first."""
    all_parms = [("TRANSFORMER_GROUP", ""), ("XFORMER_NAME", name)]
    if parms:
        all_parms += parms
    parm_lines = "\n".join(
        f'#!     <XFORM_PARM PARM_NAME="{k}" PARM_VALUE="{v}"/>'
        for k, v in all_parms
    )
    return (
        f'#! <TRANSFORMER\n'
        f'#!   IDENTIFIER="{ident}"\n'
        f'#!   TYPE="{typ}"\n'
        f'#!   VERSION="{version}"\n'
        f'#!   POSITION="{x} {y}"\n'
        f'#!   BOUNDING_RECT="{x} {y} {w} {h}"\n'
        f'#!   ORDER="{order}"\n'
        f'#!   COLLAPSED="false"\n'
        f'#!   ENABLED="true"\n'
        f'#!   PARMS_EDITED="true"\n'
        f'#! >\n'
        f'{parm_lines}\n'
        f'#! </TRANSFORMER>'
    )

def feat_link(ident, src_node, tgt_node, src_port, tgt_port="-1"):
    """Wire between two nodes. src_port = plain port name ('CREATED', 'OUTPUT', etc.)"""
    return (
        f'#! <FEAT_LINK\n'
        f'#!   IDENTIFIER="{ident}"\n'
        f'#!   SOURCE_NODE="{src_node}"\n'
        f'#!   TARGET_NODE="{tgt_node}"\n'
        f'#!   SOURCE_PORT_DESC="{src_port}"\n'
        f'#!   TARGET_PORT_DESC="{tgt_port}"\n'
        f'#!   ENABLED="true"\n'
        f'#!   EXECUTION_IDX="0"\n'
        f'#!   HIDDEN="false"\n'
        f'#!   COLOUR="{LINK_COLOUR}"\n'
        f'#!   PEN_WIDTH="4"\n'
        f'#!   PEN_STYLE="1"\n'
        f'#!   LINK_STYLE_NAME="&lt;Default&gt;"\n'
        f'#!   EXTRA_POINTS=""\n'
        f'#! />'
    )

def build_xml(datasets, feature_types, transformers, feat_links,
              global_params=None, fmeserver_writer_datasets=None):
    """Assemble all XML sections in Workbench order."""
    ds_inner = "\n".join(datasets) if datasets else ""
    ft_inner = "\n".join(feature_types) if feature_types else ""
    tr_inner = "\n".join(transformers)
    fl_inner = "\n".join(feat_links)

    gp_inner = ""
    if global_params:
        gp_inner = "\n".join(
            f'#! <GLOBAL_PARAMETER\n'
            f'#!   GUI_LINE="{gui}"\n'
            f'#!   DEFAULT_VALUE="{dflt}"\n'
            f'#!   IS_STAND_ALONE="false"\n'
            f'#! />'
            for gui, dflt in global_params
        )

    wd_inner = ""
    if fmeserver_writer_datasets:
        wd_inner = "\n".join(
            f'#! <DATASET\n'
            f'#!   NAME="{kw}"\n'
            f'#!   OVERRIDE="-{kw}_DATASET"\n'
            f'#!   DATASET="{kw}/{slug}"\n'
            f'#! />'
            for kw, slug in fmeserver_writer_datasets
        )

    return (
        f'#! <DATASETS>\n{ds_inner}\n#! </DATASETS>\n'
        f'#! <DATA_TYPES>\n#! </DATA_TYPES>\n'
        f'#! <GEOM_TYPES>\n#! </GEOM_TYPES>\n'
        f'#! <FEATURE_TYPES>\n{ft_inner}\n#! </FEATURE_TYPES>\n'
        f'#! <FMESERVER>\n'
        f'#! <READER_DATASETS>\n#! </READER_DATASETS>\n'
        f'#! <WRITER_DATASETS>\n{wd_inner}\n#! </WRITER_DATASETS>\n'
        f'#! </FMESERVER>\n'
        f'#! <GLOBAL_PARAMETERS>\n{gp_inner}\n#! </GLOBAL_PARAMETERS>\n'
        f'#! <USER_PARAMETERS>\n#! <PARAMETER_INFO>\n#! </PARAMETER_INFO>\n#! </USER_PARAMETERS>\n'
        f'#! <COMMENTS>\n#! </COMMENTS>\n'
        f'#! <CONSTANTS>\n#! </CONSTANTS>\n'
        f'#! <BOOKMARKS>\n#! </BOOKMARKS>\n'
        f'#! <TRANSFORMERS>\n{tr_inner}\n#! </TRANSFORMERS>\n'
        f'#! <FEAT_LINKS>\n{fl_inner}\n#! </FEAT_LINKS>\n'
        f'#! <BREAKPOINTS>\n#! </BREAKPOINTS>'
    )

def write_fmw(path, header_xml, fml_lines):
    content = header_xml + "\n" + "\n".join(fml_lines) + "\n"
    with open(path, "w") as f:
        f.write(content)
    size = os.path.getsize(path)
    print(f"  wrote {path} ({size} bytes)")

# ── layout constants ──────────────────────────────────────────────────────────
CX, CW = 100, 220    # Creator col
AX, AW = 440, 280    # AttributeCreator col
TX, TW = 840, 280    # middle transformer col
FX, FW = 1240, 200   # feature-type (writer) col
H = 71

# ══════════════════════════════════════════════════════════════════════════════
# 1. hello_world  Creator → AttributeCreator → Output [TEXTLINE]
# ══════════════════════════════════════════════════════════════════════════════
def gen_hello_world():
    path = f"{WBDIR}/hello_world.fmw"
    Y = 100
    datasets   = [textline_dataset("TEXTLINE_1", "DestDataset_TEXTLINE")]
    feat_types = [feature_type_node(10, "Output", FX, Y, FW, H, 1, "TEXTLINE_1",
                                    attrs=[("fme_text_string", "char(4096)")])]
    transformers = [
        transformer_node(1, "Creator", 7, "Creator", CX, Y, CW, H, 10,
                         parms=[("GEOMTYPE", "Geometry Object"), ("GEOM", NULL_GEOM_XML),
                                ("COORDSYS", ""), ("NUM", "1"), ("ATEND", "no"),
                                ("CRE_ATTR", "_creation_instance")]),
        transformer_node(2, "AttributeCreator", 11, "AttributeCreator", AX, Y, AW, H, 20,
                         parms=[("ATTRIBUTE_GRP", ""), ("ATTRIBUTE_HANDLING", ""),
                                ("ATTR_TABLE",
                                 '&quot;&quot; message SET_TO Hello&lt;comma&gt;&lt;space&gt;World! '
                                 'varchar&lt;openparen&gt;255&lt;closeparen&gt; '
                                 '&quot;&quot; fme_text_string SET_TO Hello&lt;comma&gt;&lt;space&gt;World! '
                                 'varchar&lt;openparen&gt;4096&lt;closeparen&gt;'),
                                ("INPUT_PORT_CONNECTED", "CONNECTED"),
                                ("MULTI_FEATURE_MODE", "NO"), ("NULL_ATTR_MODE", "NO_OP")]),
    ]
    links = [
        feat_link(3, 1, 2,  "CREATED"),
        feat_link(4, 2, 10, "OUTPUT"),
    ]
    gp  = [("GUI FILENAME DestDataset_TEXTLINE Text_Files(*.txt)|*.txt Destination Text File:",
             "/tmp/hello_world_output.txt")]
    fms = [("TEXTLINE_1", "hello_world")]
    xml = "\n".join([
        workspace_open("Hello World", "Creator + AttributeCreator → TEXTLINE writer",
                       (60, 60), (1500, 280)),
        build_xml(datasets, feat_types, transformers, links, gp, fms),
        workspace_close(),
    ])
    fml = [
        f"#    Command line: /opt/fme-form-2026.1/fme {path}", "#",
        "FME_PYTHON_VERSION 312", "ARCGIS_COMPATIBILITY ARCGIS_AUTO",
        "READER_TYPE NULL", "WRITER_TYPE TEXTLINE", "WRITER_KEYWORD TEXTLINE_1",
        "DEFAULT_MACRO DestDataset_TEXTLINE /tmp/hello_world_output.txt",
        'TEXTLINE_1_DATASET "$(DestDataset_TEXTLINE)"',
        "TEXTLINE_1_LINE_TERMINATOR LF",
        f"FACTORY_DEF * CreationFactory FACTORY_NAME Creator CREATE_AT_END no "
        f"OUTPUT FEATURE_TYPE _____CREATED______ @Geometry(FROM_ENCODED_STRING,{NULL_GEOM_FML})",
        "FACTORY_DEF * TeeFactory FACTORY_NAME AttributeCreator "
        "INPUT FEATURE_TYPE _____CREATED______ NUMBER_OF_COPIES 1 "
        "OUTPUT FEATURE_TYPE Output "
        "@SupplyAttributes(ENCODED,message,Hello\\,<space>World!) "
        "@SupplyAttributes(ENCODED,fme_text_string,Hello\\,<space>World!)",
        "TEXTLINE_1_DEF Output \\", "fme_text_string char(4096)",
    ]
    write_fmw(path, xml, fml)

# ══════════════════════════════════════════════════════════════════════════════
# 2. hello_world_csv  Creator → AttributeCreator → hello_world [CSV]
# ══════════════════════════════════════════════════════════════════════════════
def gen_hello_world_csv():
    path = f"{WBDIR}/hello_world_csv.fmw"
    Y = 100
    datasets   = [csv_dataset("CSV_1", "DestDataset_CSV")]
    feat_types = [feature_type_node(10, "hello_world", FX, Y, FW, H, 1, "CSV_1",
                                    attrs=[("message", "char(255)")])]
    transformers = [
        transformer_node(1, "Creator", 7, "Creator", CX, Y, CW, H, 10,
                         parms=[("GEOMTYPE", "Geometry Object"), ("GEOM", NULL_GEOM_XML),
                                ("COORDSYS", ""), ("NUM", "1"), ("ATEND", "no"),
                                ("CRE_ATTR", "_creation_instance")]),
        transformer_node(2, "AttributeCreator", 11, "AttributeCreator", AX, Y, AW, H, 20,
                         parms=[("ATTRIBUTE_GRP", ""), ("ATTRIBUTE_HANDLING", ""),
                                ("ATTR_TABLE",
                                 '&quot;&quot; message SET_TO Hello&lt;comma&gt;&lt;space&gt;World! '
                                 'varchar&lt;openparen&gt;255&lt;closeparen&gt;'),
                                ("INPUT_PORT_CONNECTED", "CONNECTED"),
                                ("MULTI_FEATURE_MODE", "NO"), ("NULL_ATTR_MODE", "NO_OP")]),
    ]
    links = [feat_link(3, 1, 2, "CREATED"), feat_link(4, 2, 10, "OUTPUT")]
    gp  = [("GUI DIRNAME DestDataset_CSV CSV_Files(*.csv)|*.csv|All_Files|* Destination CSV Folder:",
             "/tmp/csv_output")]
    fms = [("CSV_1", "hello_world_csv")]
    xml = "\n".join([
        workspace_open("Hello World CSV", "Creator + AttributeCreator → CSV writer",
                       (60, 60), (1500, 280)),
        build_xml(datasets, feat_types, transformers, links, gp, fms),
        workspace_close(),
    ])
    fml = [
        f"#    Command line: /opt/fme-form-2026.1/fme {path}", "#",
        "FME_PYTHON_VERSION 312", "ARCGIS_COMPATIBILITY ARCGIS_AUTO",
        "READER_TYPE NULL", "WRITER_TYPE CSV", "WRITER_KEYWORD CSV_1",
        "DEFAULT_MACRO DestDataset_CSV /tmp/csv_output",
        'CSV_1_DATASET "$(DestDataset_CSV)"', "CSV_1_SEPARATOR ,",
        "CSV_1_FIELD_NAMES yes", "CSV_1_EXTENSION csv",
        f"FACTORY_DEF * CreationFactory FACTORY_NAME Creator CREATE_AT_END no "
        f"OUTPUT FEATURE_TYPE _____CREATED______ @Geometry(FROM_ENCODED_STRING,{NULL_GEOM_FML})",
        "FACTORY_DEF * TeeFactory FACTORY_NAME AttributeCreator "
        "INPUT FEATURE_TYPE _____CREATED______ NUMBER_OF_COPIES 1 "
        "OUTPUT FEATURE_TYPE hello_world "
        "@SupplyAttributes(ENCODED,message,Hello\\,<space>World!)",
        "CSV_1_DEF hello_world \\", "message char(255)",
    ]
    write_fmw(path, xml, fml)

# ══════════════════════════════════════════════════════════════════════════════
# 3. wkt_geometry  Creator → AttributeCreator → point_feature [CSV]
# ══════════════════════════════════════════════════════════════════════════════
def gen_wkt_geometry():
    path = f"{WBDIR}/wkt_geometry.fmw"
    Y = 100
    datasets   = [csv_dataset("CSV_1", "DestDataset_CSV")]
    feat_types = [feature_type_node(10, "point_feature", FX, Y, FW, H, 1, "CSV_1",
                                    attrs=[("name", "char(255)"), ("geom_wkt", "char(255)")])]
    transformers = [
        transformer_node(1, "Creator", 7, "Creator", CX, Y, CW, H, 10,
                         parms=[("GEOMTYPE", "Geometry Object"), ("GEOM", NULL_GEOM_XML),
                                ("COORDSYS", ""), ("NUM", "1"), ("ATEND", "no"),
                                ("CRE_ATTR", "_creation_instance")]),
        transformer_node(2, "AttributeCreator", 11, "AttributeCreator", AX, Y, AW, H, 20),
    ]
    links = [feat_link(3, 1, 2, "CREATED"), feat_link(4, 2, 10, "OUTPUT")]
    gp  = [("GUI DIRNAME DestDataset_CSV CSV_Files(*.csv)|*.csv|All_Files|* Destination CSV Folder:",
             "/tmp/wkt_output")]
    fms = [("CSV_1", "wkt_geometry")]
    xml = "\n".join([
        workspace_open("WKT Geometry", "Auckland point via WKT + OGCGeometry → CSV",
                       (60, 60), (1500, 280)),
        build_xml(datasets, feat_types, transformers, links, gp, fms),
        workspace_close(),
    ])
    fml = [
        f"#    Command line: /opt/fme-form-2026.1/fme {path}", "#",
        "FME_PYTHON_VERSION 312", "ARCGIS_COMPATIBILITY ARCGIS_AUTO",
        "READER_TYPE NULL", "WRITER_TYPE CSV", "WRITER_KEYWORD CSV_1",
        "DEFAULT_MACRO DestDataset_CSV /tmp/wkt_output",
        'CSV_1_DATASET "$(DestDataset_CSV)"', "CSV_1_SEPARATOR ,",
        "CSV_1_FIELD_NAMES yes", "CSV_1_EXTENSION csv",
        f"FACTORY_DEF * CreationFactory FACTORY_NAME Creator CREATE_AT_END no "
        f"OUTPUT FEATURE_TYPE _____CREATED______ @Geometry(FROM_ENCODED_STRING,{NULL_GEOM_FML})",
        "FACTORY_DEF * TeeFactory FACTORY_NAME AttributeCreator "
        "INPUT FEATURE_TYPE _____CREATED______ NUMBER_OF_COPIES 1 "
        "OUTPUT FEATURE_TYPE point_feature "
        "@SupplyAttributes(ENCODED,name,Auckland) "
        "@SupplyAttributes(ENCODED,geom_wkt,POINT<space>(174.76<space>-36.85)) "
        "@OGCGeometry(from_attribute,wkt,geom_wkt)",
        "CSV_1_DEF point_feature \\", "name      char(255) \\", "geom_wkt  char(255)",
    ]
    write_fmw(path, xml, fml)

# ══════════════════════════════════════════════════════════════════════════════
# 4. branch_two_files  4 × (Creator + AC) → TestFactory → high/low CSV
# ══════════════════════════════════════════════════════════════════════════════
def gen_branch_two_files():
    path = f"{WBDIR}/branch_two_files.fmw"
    names  = ["Alice", "Bob", "Carol", "Dave"]
    scores = ["92", "34", "78", "45"]
    row_ys = [60, 210, 360, 510]
    cr_names = ["Creator", "Creator_2", "Creator_3", "Creator_4"]
    ac_names = ["AttributeCreator", "AttributeCreator_2", "AttributeCreator_3", "AttributeCreator_4"]

    datasets   = [csv_dataset("CSV_1", "DestDataset_CSV")]
    feat_types = [
        feature_type_node(100, "high_scores", FX,  150, FW, H, 1, "CSV_1",
                          attrs=[("name", "char(64)"), ("score", "char(16)")]),
        feature_type_node(101, "low_scores",  FX,  400, FW, H, 2, "CSV_1",
                          attrs=[("name", "char(64)"), ("score", "char(16)")]),
    ]
    transformers, links = [], []
    lid = 200
    for i, y in enumerate(row_ys):
        cid = i * 2 + 1
        aid = i * 2 + 2
        transformers.append(transformer_node(cid, "Creator", 7, cr_names[i],
                                             CX, y, CW, H, cid * 10,
                                             parms=[("GEOMTYPE", "Geometry Object"),
                                                    ("GEOM", NULL_GEOM_XML),
                                                    ("NUM", "1"), ("ATEND", "no"),
                                                    ("CRE_ATTR", "_creation_instance")]))
        transformers.append(transformer_node(aid, "AttributeCreator", 11, ac_names[i],
                                             AX, y, AW, H, aid * 10))
        links.append(feat_link(lid, cid, aid, "CREATED")); lid += 1
        links.append(feat_link(lid, aid, 9,   "OUTPUT"));  lid += 1

    transformers.append(transformer_node(9, "Tester", 4, "Tester", TX, 280, TW, H, 90))
    links.append(feat_link(lid, 9, 100, "PASSED")); lid += 1
    links.append(feat_link(lid, 9, 101, "FAILED")); lid += 1

    gp  = [("GUI DIRNAME DestDataset_CSV CSV_Files(*.csv)|*.csv|All_Files|* Destination CSV Folder:",
             "/tmp/branch_out")]
    fms = [("CSV_1", "branch_two_files")]
    xml = "\n".join([
        workspace_open("Branch Two Files",
                       "4 creators branch into high/low score CSV files via Tester",
                       (60, 10), (1500, 640)),
        build_xml(datasets, feat_types, transformers, links, gp, fms),
        workspace_close(),
    ])
    fact_names = ["C1", "C2", "C3", "C4"]
    tee_names  = ac_names
    fml = [
        f"#    Command line: /opt/fme-form-2026.1/fme {path}", "#",
        "FME_PYTHON_VERSION 312", "ARCGIS_COMPATIBILITY ARCGIS_AUTO",
        "READER_TYPE NULL", "WRITER_TYPE CSV", "WRITER_KEYWORD CSV_1",
        "DEFAULT_MACRO DestDataset_CSV /tmp/branch_out",
        'CSV_1_DATASET "$(DestDataset_CSV)"', "CSV_1_SEPARATOR ,",
        "CSV_1_FIELD_NAMES yes", "CSV_1_EXTENSION csv",
    ]
    for i in range(4):
        fml.append(
            f"FACTORY_DEF * CreationFactory FACTORY_NAME {fact_names[i]} CREATE_AT_END no "
            f"OUTPUT FEATURE_TYPE _____{fact_names[i]}______ @Geometry(FROM_ENCODED_STRING,{NULL_GEOM_FML})"
        )
        fml.append(
            f"FACTORY_DEF * TeeFactory FACTORY_NAME {tee_names[i]} "
            f"INPUT FEATURE_TYPE _____{fact_names[i]}______ NUMBER_OF_COPIES 1 "
            f"OUTPUT FEATURE_TYPE raw "
            f"@SupplyAttributes(ENCODED,name,{names[i]}) "
            f"@SupplyAttributes(ENCODED,score,{scores[i]})"
        )
    fml += [
        "FACTORY_DEF * TestFactory FACTORY_NAME ScoreBranch INPUT FEATURE_TYPE raw "
        "TEST @Value(score) >= 50 "
        "OUTPUT PASSED FEATURE_TYPE high_scores OUTPUT FAILED FEATURE_TYPE low_scores",
        "CSV_1_DEF high_scores \\", "name  char(64) \\", "score char(16)",
        "CSV_1_DEF low_scores \\",  "name  char(64) \\", "score char(16)",
    ]
    write_fmw(path, xml, fml)

# ══════════════════════════════════════════════════════════════════════════════
# 5. clipper  polygon + 2 points → ClipperFactory → 4 output CSVs
# ══════════════════════════════════════════════════════════════════════════════
def gen_clipper():
    path = f"{WBDIR}/clipper.fmw"
    rows = [100, 275, 450]
    cr_names = ["Creator", "Creator_2", "Creator_3"]
    ac_names = ["AttributeCreator", "AttributeCreator_2", "AttributeCreator_3"]

    datasets   = [csv_dataset("CSV_1", "DestDataset_CSV")]
    ft_names   = ["inside_point", "outside_point", "remnant_point", "rejected_point"]
    ft_ys      = [75, 200, 325, 450]
    port_names = ["INSIDE", "OUTSIDE", "REMNANTS", "REJECTED"]
    feat_types = [
        feature_type_node(100 + i, ft_names[i], FX, ft_ys[i], FW, H, i + 1, "CSV_1",
                          attrs=[("name", "char(255)"), ("geom_wkt", "char(255)")])
        for i in range(4)
    ]
    transformers, links = [], []
    lid = 200
    for i, y in enumerate(rows):
        cid = i * 2 + 1
        aid = i * 2 + 2
        transformers.append(transformer_node(cid, "Creator", 7, cr_names[i],
                                             CX, y, CW, H, cid * 10,
                                             parms=[("GEOMTYPE", "Geometry Object"),
                                                    ("GEOM", NULL_GEOM_XML),
                                                    ("NUM", "1"), ("ATEND", "no"),
                                                    ("CRE_ATTR", "_creation_instance")]))
        transformers.append(transformer_node(aid, "AttributeCreator", 11, ac_names[i],
                                             AX, y, AW, H, aid * 10))
        links.append(feat_link(lid, cid, aid, "CREATED")); lid += 1

    transformers.append(transformer_node(7, "Clipper", 16, "Clipper", TX, 275, 220, H, 70,
                                         parms=[("MULTIPLE_CLIPPERS", "YES"),
                                                ("CLIPPERS_FIRST", "NO"),
                                                ("OVERLAPPING_CLIPPERS", "CLIP_OUTSIDE"),
                                                ("BOUNDARY_CASES", "INSIDE"),
                                                ("INVALID_PARTS_HANDLING", "REJECT_WHOLE")]))
    # AC outputs → Clipper inputs
    links.append(feat_link(lid, 2, 7, "OUTPUT")); lid += 1   # polygon → CLIPPER
    links.append(feat_link(lid, 4, 7, "OUTPUT")); lid += 1   # Auckland → CANDIDATE
    links.append(feat_link(lid, 6, 7, "OUTPUT")); lid += 1   # Dunedin → CANDIDATE
    # Clipper → feature types
    for i in range(4):
        links.append(feat_link(lid, 7, 100 + i, port_names[i])); lid += 1

    gp  = [("GUI DIRNAME DestDataset_CSV CSV_Files(*.csv)|*.csv|All_Files|* Destination CSV Folder:",
             "/tmp/clipper_output")]
    fms = [("CSV_1", "clipper")]
    xml = "\n".join([
        workspace_open("Clipper",
                       "Auckland (inside) and Dunedin (outside) points clipped by NZ North Island polygon",
                       (60, 35), (1500, 580)),
        build_xml(datasets, feat_types, transformers, links, gp, fms),
        workspace_close(),
    ])
    fml = [
        f"#    Command line: /opt/fme-form-2026.1/fme {path}", "#",
        "FME_PYTHON_VERSION 312", "ARCGIS_COMPATIBILITY ARCGIS_AUTO",
        "READER_TYPE NULL", "WRITER_TYPE CSV", "WRITER_KEYWORD CSV_1",
        "DEFAULT_MACRO DestDataset_CSV /tmp/clipper_output",
        'CSV_1_DATASET "$(DestDataset_CSV)"', "CSV_1_SEPARATOR ,",
        "CSV_1_FIELD_NAMES yes", "CSV_1_EXTENSION csv",
        f"FACTORY_DEF * CreationFactory FACTORY_NAME CreateClipperNull CREATE_AT_END no OUTPUT FEATURE_TYPE _____clipper_null______ @Geometry(FROM_ENCODED_STRING,{NULL_GEOM_FML})",
        "FACTORY_DEF * TeeFactory FACTORY_NAME AttributeCreator INPUT FEATURE_TYPE _____clipper_null______ NUMBER_OF_COPIES 1 OUTPUT FEATURE_TYPE clipper_geom @SupplyAttributes(ENCODED,geom_wkt,POLYGON<space>((172<space>-38,<space>177<space>-38,<space>177<space>-34,<space>172<space>-34,<space>172<space>-38))) @OGCGeometry(from_attribute,wkt,geom_wkt)",
        f"FACTORY_DEF * CreationFactory FACTORY_NAME CreateAucklandNull CREATE_AT_END no OUTPUT FEATURE_TYPE _____auck_null______ @Geometry(FROM_ENCODED_STRING,{NULL_GEOM_FML})",
        "FACTORY_DEF * TeeFactory FACTORY_NAME AttributeCreator_2 INPUT FEATURE_TYPE _____auck_null______ NUMBER_OF_COPIES 1 OUTPUT FEATURE_TYPE candidate_geom @SupplyAttributes(ENCODED,name,Auckland) @SupplyAttributes(ENCODED,geom_wkt,POINT<space>(174.76<space>-36.85)) @OGCGeometry(from_attribute,wkt,geom_wkt)",
        f"FACTORY_DEF * CreationFactory FACTORY_NAME CreateDunedinNull CREATE_AT_END no OUTPUT FEATURE_TYPE _____dun_null______ @Geometry(FROM_ENCODED_STRING,{NULL_GEOM_FML})",
        "FACTORY_DEF * TeeFactory FACTORY_NAME AttributeCreator_3 INPUT FEATURE_TYPE _____dun_null______ NUMBER_OF_COPIES 1 OUTPUT FEATURE_TYPE candidate_geom @SupplyAttributes(ENCODED,name,Dunedin) @SupplyAttributes(ENCODED,geom_wkt,POINT<space>(170.50<space>-45.87)) @OGCGeometry(from_attribute,wkt,geom_wkt)",
        "FACTORY_DEF * ClipperFactory FACTORY_NAME Clipper INPUT CLIPPER FEATURE_TYPE clipper_geom INPUT CANDIDATE FEATURE_TYPE candidate_geom OUTPUT INSIDE FEATURE_TYPE inside_point OUTPUT OUTSIDE FEATURE_TYPE outside_point OUTPUT REMNANTS FEATURE_TYPE remnant_point OUTPUT REJECTED FEATURE_TYPE rejected_point",
        "CSV_1_DEF inside_point \\",   "name char(255) \\", "geom_wkt char(255)",
        "CSV_1_DEF outside_point \\",  "name char(255) \\", "geom_wkt char(255)",
        "CSV_1_DEF remnant_point \\",  "name char(255) \\", "geom_wkt char(255)",
        "CSV_1_DEF rejected_point \\", "name char(255) \\", "geom_wkt char(255)",
    ]
    write_fmw(path, xml, fml)

# ══════════════════════════════════════════════════════════════════════════════
# 6. duplicate_remover  3 × (Creator + AC) → DuplicateFilter → unique/dropped
# ══════════════════════════════════════════════════════════════════════════════
def gen_duplicate_remover():
    path = f"{WBDIR}/duplicate_remover.fmw"
    names  = ["Alice", "Bob", "Alice"]
    scores = ["92",    "74",  "99"]
    row_ys = [100, 275, 450]
    cr_names = ["Creator", "Creator_2", "Creator_3"]
    ac_names = ["AttributeCreator", "AttributeCreator_2", "AttributeCreator_3"]

    datasets   = [csv_dataset("CSV_1", "DestDataset_CSV")]
    feat_types = [
        feature_type_node(100, "unique_records", FX, 150, FW, H, 1, "CSV_1",
                          attrs=[("name", "char(64)"), ("score", "char(16)")]),
        feature_type_node(101, "dropped",        FX, 350, FW, H, 2, "CSV_1",
                          attrs=[("name", "char(64)"), ("score", "char(16)")]),
    ]
    transformers, links = [], []
    lid = 200
    for i, y in enumerate(row_ys):
        cid = i * 2 + 1
        aid = i * 2 + 2
        transformers.append(transformer_node(cid, "Creator", 7, cr_names[i],
                                             CX, y, CW, H, cid * 10,
                                             parms=[("GEOMTYPE", "Geometry Object"),
                                                    ("GEOM", NULL_GEOM_XML),
                                                    ("NUM", "1"), ("ATEND", "no"),
                                                    ("CRE_ATTR", "_creation_instance")]))
        transformers.append(transformer_node(aid, "AttributeCreator", 11, ac_names[i],
                                             AX, y, AW, H, aid * 10))
        links.append(feat_link(lid, cid, aid, "CREATED")); lid += 1
        links.append(feat_link(lid, aid, 7,   "OUTPUT"));  lid += 1

    transformers.append(transformer_node(7, "DuplicateFilter", 6, "DuplicateFilter",
                                         TX, 275, TW, H, 70,
                                         parms=[("KEYATTR", "name"),
                                                ("INPUT_ORDERED_CHOICE_LOOKUP", "NO"),
                                                ("PRESERVE_FEATURE_ORDER", "PER_OUTPUT_PORT")]))
    links.append(feat_link(lid, 7, 100, "UNIQUE"));    lid += 1
    links.append(feat_link(lid, 7, 101, "DUPLICATE")); lid += 1

    gp  = [("GUI DIRNAME DestDataset_CSV CSV_Files(*.csv)|*.csv|All_Files|* Destination CSV Folder:",
             "/tmp/dedup_output")]
    fms = [("CSV_1", "duplicate_remover")]
    xml = "\n".join([
        workspace_open("Duplicate Remover",
                       "3 features (Alice x2) deduplicated by name → unique/dropped CSVs",
                       (60, 60), (1500, 580)),
        build_xml(datasets, feat_types, transformers, links, gp, fms),
        workspace_close(),
    ])
    fact_names = ["C1", "C2", "C3"]
    fml = [
        f"#    Command line: /opt/fme-form-2026.1/fme {path}", "#",
        "FME_PYTHON_VERSION 312", "ARCGIS_COMPATIBILITY ARCGIS_AUTO",
        "READER_TYPE NULL", "WRITER_TYPE CSV", "WRITER_KEYWORD CSV_1",
        "DEFAULT_MACRO DestDataset_CSV /tmp/dedup_output",
        'CSV_1_DATASET "$(DestDataset_CSV)"', "CSV_1_SEPARATOR ,",
        "CSV_1_FIELD_NAMES yes", "CSV_1_EXTENSION csv",
    ]
    for i in range(3):
        fml.append(
            f"FACTORY_DEF * CreationFactory FACTORY_NAME {fact_names[i]} CREATE_AT_END no "
            f"OUTPUT FEATURE_TYPE _____{fact_names[i]}______ @Geometry(FROM_ENCODED_STRING,{NULL_GEOM_FML})"
        )
        fml.append(
            f"FACTORY_DEF * TeeFactory FACTORY_NAME {ac_names[i]} "
            f"INPUT FEATURE_TYPE _____{fact_names[i]}______ NUMBER_OF_COPIES 1 "
            f"OUTPUT FEATURE_TYPE raw "
            f"@SupplyAttributes(ENCODED,name,{names[i]}) "
            f"@SupplyAttributes(ENCODED,score,{scores[i]})"
        )
    fml += [
        "FACTORY_DEF * DuplicateRemoverFactory FACTORY_NAME DuplicateFilter "
        "INPUT FEATURE_TYPE raw KEY_ATTRIBUTES name INPUT_IS_ORDERED NO "
        "OUTPUT UNIQUE FEATURE_TYPE unique_records "
        "OUTPUT DUPLICATE FEATURE_TYPE dropped",
        "CSV_1_DEF unique_records \\", "name  char(64) \\", "score char(16)",
        "CSV_1_DEF dropped \\",        "name  char(64) \\", "score char(16)",
    ]
    write_fmw(path, xml, fml)

# ── run ───────────────────────────────────────────────────────────────────────
for fn in (gen_hello_world, gen_hello_world_csv, gen_wkt_geometry,
           gen_branch_two_files, gen_clipper, gen_duplicate_remover):
    print(f"\n{fn.__name__}")
    fn()

print("\nDone.")
