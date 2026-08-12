import os
import glob
import re
import xml.etree.ElementTree as ET
import xml.dom.minidom as minidom
import zipfile
import argparse
import uuid

def extract_value(pattern, content, default=""):
    match = re.search(pattern, content)
    return match.group(1) if match else default

def parse_curve_data(data_string):
    values = data_string.split(',')
    return ' '.join([val.strip() for val in values])

def lrtemplate_to_xmp(lrtemplate_data):
    xmpmeta = ET.Element("x:xmpmeta", {
        "xmlns:x": "adobe:ns:meta/",
        "xmlns:rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    })
    rdf = ET.SubElement(xmpmeta, "rdf:RDF")
    description = ET.SubElement(rdf, "rdf:Description")
    description.set("xmlns:crs", "http://ns.adobe.com/camera-raw-settings/1.0/")
    
    # Extract values
    
    settings = {
        "WhiteBalance": extract_value(r'WhiteBalance\s*=\s*"([^"]+)"', lrtemplate_data, "As Shot"),
        "Sharpness": extract_value(r'Sharpness\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "25"),
        "ColorNoiseReduction": extract_value(r'ColorNoiseReduction\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "25"),
        "ConvertToGrayscale": extract_value(r'ConvertToGrayscale\s*=\s*([\w]+)', lrtemplate_data, "true"),
        "ProcessVersion": extract_value(r'ProcessVersion\s*=\s*"([\d.]+)"', lrtemplate_data, "10.0"),
        "CameraProfile": extract_value(r'CameraProfile\s*=\s*"([^"]+)"', lrtemplate_data, "Adobe Standard"),
        "ToneCurveName2012": extract_value(r'ToneCurveName2012\s*=\s*"([^"]+)"', lrtemplate_data, "Custom"),
        "Exposure2012": extract_value(r'Exposure2012\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "Contrast2012": extract_value(r'Contrast2012\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "Highlights2012": extract_value(r'Highlights2012\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "-2"),
        "Shadows2012": extract_value(r'Shadows2012\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "-2"),
        "Whites2012": extract_value(r'Whites2012\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "-10"),
        "Blacks2012": extract_value(r'Blacks2012\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "-10"),
        "Clarity2012": extract_value(r'Clarity2012\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "+10"),
        "Dehaze": extract_value(r'Dehaze\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "AutoLateralCA": extract_value(r'AutoLateralCA\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "BlueHue": extract_value(r'BlueHue\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "BlueSaturation": extract_value(r'BlueSaturation\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "ChromaticAberrationB": extract_value(r'ChromaticAberrationB\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "ChromaticAberrationR": extract_value(r'ChromaticAberrationR\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "GreenHue": extract_value(r'GreenHue\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "GreenSaturation": extract_value(r'GreenSaturation\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "RedHue": extract_value(r'RedHue\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "RedSaturation": extract_value(r'RedSaturation\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "ShadowTint": extract_value(r'ShadowTint\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "VignetteAmount": extract_value(r'VignetteAmount\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data, "0"),
        "EnableCalibration": extract_value(r'EnableCalibration\s*=\s*([\w]+)', lrtemplate_data, "true"),
        "EnableColorAdjustments": extract_value(r'EnableColorAdjustments\s*=\s*([\w]+)', lrtemplate_data, "true"),
        "EnableDetail": extract_value(r'EnableDetail\s*=\s*([\w]+)', lrtemplate_data, "true"),
        "EnableEffects": extract_value(r'EnableEffects\s*=\s*([\w]+)', lrtemplate_data, "true"),
        "EnableSplitToning": extract_value(r'EnableSplitToning\s*=\s*([\w]+)', lrtemplate_data, "true"),
        "Saturation": extract_value(r'\bSaturation\b\s*=\s*(-?\d+)', lrtemplate_data),
        "HueAdjustmentRed": extract_value(r'HueAdjustmentRed\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "HueAdjustmentOrange": extract_value(r'HueAdjustmentOrange\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "HueAdjustmentYellow": extract_value(r'HueAdjustmentYellow\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),  
        "HueAdjustmentGreen": extract_value(r'HueAdjustmentGreen\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "HueAdjustmentAqua": extract_value(r'HueAdjustmentAqua\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "HueAdjustmentBlue": extract_value(r'HueAdjustmentBlue\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "HueAdjustmentPurple": extract_value(r'HueAdjustmentPurple\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "HueAdjustmentMagenta": extract_value(r'HueAdjustmentMagenta\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SaturationAdjustmentRed": extract_value(r'SaturationAdjustmentRed\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SaturationAdjustmentOrange": extract_value(r'SaturationAdjustmentOrange\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SaturationAdjustmentYellow": extract_value(r'SaturationAdjustmentYellow\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SaturationAdjustmentGreen": extract_value(r'SaturationAdjustmentGreen\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SaturationAdjustmentAqua": extract_value(r'SaturationAdjustmentAqua\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SaturationAdjustmentBlue": extract_value(r'SaturationAdjustmentBlue\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SaturationAdjustmentPurple": extract_value(r'SaturationAdjustmentPurple\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SaturationAdjustmentMagenta": extract_value(r'SaturationAdjustmentMagenta\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceAdjustmentRed": extract_value(r'LuminanceAdjustmentRed\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceAdjustmentOrange": extract_value(r'LuminanceAdjustmentOrange\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceAdjustmentYellow": extract_value(r'LuminanceAdjustmentYellow\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceAdjustmentGreen": extract_value(r'LuminanceAdjustmentGreen\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceAdjustmentAqua": extract_value(r'LuminanceAdjustmentAqua\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceAdjustmentBlue": extract_value(r'LuminanceAdjustmentBlue\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceAdjustmentPurple": extract_value(r'LuminanceAdjustmentPurple\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceAdjustmentMagenta": extract_value(r'LuminanceAdjustmentMagenta\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "ToneCurvePV2012": parse_curve_data(extract_value(r'ToneCurvePV2012\s*=\s*\{([^\}]+)\}', lrtemplate_data)), 
        "ToneCurvePV2012Red": parse_curve_data(extract_value(r'ToneCurvePV2012Red\s*=\s*\{([^\}]+)\}', lrtemplate_data)),
        "ToneCurvePV2012Green": parse_curve_data(extract_value(r'ToneCurvePV2012Green\s*=\s*\{([^\}]+)\}', lrtemplate_data)),
        "ToneCurvePV2012Blue": parse_curve_data(extract_value(r'ToneCurvePV2012Blue\s*=\s*\{([^\}]+)\}', lrtemplate_data)),
        "PostCropVignetteFeather": extract_value(r'PostCropVignetteFeather\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "PostCropVignetteMidpoint": extract_value(r'PostCropVignetteMidpoint\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "PostCropVignetteRoundness": extract_value(r'PostCropVignetteRoundness\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "PostCropVignetteStyle": extract_value(r'PostCropVignetteStyle\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SharpenDetail": extract_value(r'SharpenDetail\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SharpenEdgeMasking": extract_value(r'SharpenEdgeMasking\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SharpenRadius": extract_value(r'SharpenRadius\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "GrainAmount": extract_value(r'GrainAmount\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "GrainFrequency": extract_value(r'GrainFrequency\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "GrainSize": extract_value(r'GrainSize\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SplitToningBalance": extract_value(r'SplitToningBalance\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SplitToningHighlightHue": extract_value(r'SplitToningHighlightHue\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SplitToningHighlightSaturation": extract_value(r'SplitToningHighlightSaturation\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SplitToningShadowHue": extract_value(r'SplitToningShadowHue\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "SplitToningShadowSaturation": extract_value(r'SplitToningShadowSaturation\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "IncrementalTemperature": extract_value(r'IncrementalTemperature\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "IncrementalTint": extract_value(r'IncrementalTint\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceNoiseReductionContrast": extract_value(r'LuminanceNoiseReductionContrast\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "LuminanceNoiseReductionDetail": extract_value(r'LuminanceNoiseReductionDetail\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "ColorNoiseReductionDetail": extract_value(r'ColorNoiseReductionDetail\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "ColorNoiseReductionSmoothness": extract_value(r'ColorNoiseReductionSmoothness\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "ParametricDarks": extract_value(r'ParametricDarks\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "ParametricLights": extract_value(r'ParametricLights\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "ParametricShadowSplit": extract_value(r'ParametricShadowSplit\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "ParametricMidtoneSplit": extract_value(r'ParametricMidtoneSplit\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "ParametricHighlightSplit": extract_value(r'ParametricHighlightSplit\s*=\s*([-]?\d+(?:\.\d+)?)', lrtemplate_data),
        "Vibrance": extract_value(r'\bVibrance\b\s*=\s*(-?\d+)', lrtemplate_data),        
    }

    for key, value in settings.items():
        ET.SubElement(description, f"crs:{key}").text = value

    # Convert to string and pretty-print
    xml_string = ET.tostring(xmpmeta, encoding="unicode")
    xml_pretty = minidom.parseString(xml_string).toprettyxml(indent="  ")

    return xml_pretty

def zip_file(filename):
    zip_filename = filename + ".zip"
    with zipfile.ZipFile(zip_filename, 'w') as zipf:
        zipf.write(filename)
    # Remove the original file after archiving (if desired)
    # os.remove(filename)

# --- new: XMP -> lrtemplate conversion helpers ---
def _localname(tag):
    return tag.split('}')[-1] if '}' in tag else tag

def _is_number(s):
    if s is None:
        return False
    return re.fullmatch(r'[-+]?\d+(\.\d+)?', s.strip()) is not None

def _format_lr_value(key, value):
    if value is None:
        return ''
    v = value.strip()
    # handle curve arrays which were converted to space-separated in XMP writer
    if key.startswith("ToneCurvePV2012") and v:
        parts = [p for p in re.split(r'\s+', v) if p != '']
        return "{%s}" % (', '.join(parts))
    # XMP stores booleans capitalized ("True"/"False"); Lua only recognizes the
    # lowercase keywords true/false. "True"/"False" would parse as undefined
    # globals (nil), silently dropping the setting, so normalize the case here.
    if v.lower() in ('true', 'false'):
        return v.lower()
    if _is_number(v):
        # Lightroom's own .lrtemplate files never use a leading "+" on numbers
        # (e.g. "5" not "+5"); strip it so the output matches real templates.
        return v[1:] if v.startswith('+') else v
    # otherwise quote the string
    return f'"{v}"'

def _rdf_items(elem):
    """Return the <rdf:li> item elements for an RDF container element, transparently
    descending through the single <rdf:Seq>/<rdf:Bag>/<rdf:Alt> wrapper XMP always
    inserts between a property element and its list items.
    """
    if elem is None:
        return []
    container = elem
    for child in elem:
        lname = _localname(child.tag)
        if lname in ("Seq", "Bag", "Alt"):
            container = child
            break
    return [c for c in container if _localname(c.tag) == "li"]

def _collect_mask_corrections(mask_group_elem, corrections_lua):
    """Parse a <crs:MaskGroupBasedCorrections> element (one <rdf:li><rdf:Description>
    per local adjustment) and populate corrections_lua with Lua table text, bucketed
    by correction type (GradientBasedCorrections / CircularGradientBasedCorrections /
    PaintBasedCorrections) to match how real .lrtemplate files store local edits.
    """
    BUCKET_BY_MASK_TYPE = {
        "Mask/Gradient": "GradientBasedCorrections",
        "Mask/CircularGradient": "CircularGradientBasedCorrections",
        "Mask/Paint": "PaintBasedCorrections",
    }

    for li in _rdf_items(mask_group_elem):
        corr_desc = None
        for child in li.iter():
            if _localname(child.tag) == "Description":
                corr_desc = child
                break
        if corr_desc is None:
            continue

        corr_attrs = {_localname(k): v for k, v in corr_desc.attrib.items()}
        sync_id = corr_attrs.get("CorrectionSyncID", str(uuid.uuid4()).upper())

        # Gather the mask(s) under crs:CorrectionMasks
        mask_blocks = []
        bucket = None
        ref_x_vals, ref_y_vals = [], []
        for mgc_child in corr_desc:
            if _localname(mgc_child.tag) != "CorrectionMasks":
                continue
            for mask_li in _rdf_items(mgc_child):
                # mask attributes live directly on the <rdf:li>
                m_attrs = {_localname(k): v for k, v in mask_li.attrib.items()}
                if not m_attrs:
                    # some exports nest an extra <rdf:Description>
                    for c in mask_li.iter():
                        if _localname(c.tag) == "Description":
                            m_attrs = {_localname(k): v for k, v in c.attrib.items()}
                            break
                what = m_attrs.get("What", "Mask/Gradient")
                if bucket is None:
                    bucket = BUCKET_BY_MASK_TYPE.get(what, "GradientBasedCorrections")

                mask_lines = [f'\t\t\t\t\t\tWhat = "{what}",']
                mask_id = m_attrs.get("MaskSyncID", str(uuid.uuid4()).upper())
                mask_lines.append(f'\t\t\t\t\t\tMaskID = "{mask_id}",')
                for src_key, out_key in (
                    ("MaskValue", "MaskValue"), ("MaskActive", "MaskActive"),
                    ("MaskInverted", "MaskInverted"),
                    ("ZeroX", "ZeroX"), ("ZeroY", "ZeroY"),
                    ("FullX", "FullX"), ("FullY", "FullY"),
                    ("Top", "Top"), ("Left", "Left"), ("Bottom", "Bottom"), ("Right", "Right"),
                    ("Angle", "Angle"), ("Midpoint", "Midpoint"), ("Roundness", "Roundness"),
                    ("Feather", "Feather"), ("Flipped", "Flipped"),
                ):
                    if src_key in m_attrs:
                        mask_lines.append(f'\t\t\t\t\t\t{out_key} = {_format_lr_value(out_key, m_attrs[src_key])},')
                        if src_key in ("ZeroX", "FullX", "Left", "Right"):
                            ref_x_vals.append(float(m_attrs[src_key]))
                        if src_key in ("ZeroY", "FullY", "Top", "Bottom"):
                            ref_y_vals.append(float(m_attrs[src_key]))
                mask_blocks.append('\t\t\t\t\t{\n' + '\n'.join(mask_lines) + '\n\t\t\t\t\t},')

        if bucket is None:
            bucket = "GradientBasedCorrections"

        lines = ['\t\t\t\t{']
        lines.append('\t\t\t\t\tWhat = "Correction",')
        lines.append(f'\t\t\t\t\tCorrectionID = "{sync_id}",')
        if "CorrectionAmount" in corr_attrs:
            lines.append(f'\t\t\t\t\tCorrectionAmount = {_format_lr_value("CorrectionAmount", corr_attrs["CorrectionAmount"])},')
        if "CorrectionActive" in corr_attrs:
            lines.append(f'\t\t\t\t\tCorrectionActive = {_format_lr_value("CorrectionActive", corr_attrs["CorrectionActive"])},')
        # pass through all Local* sliders (LocalExposure2012, LocalContrast2012, etc.)
        for k, v in corr_attrs.items():
            if k.startswith("Local"):
                lines.append(f'\t\t\t\t\t{k} = {_format_lr_value(k, v)},')
        if ref_x_vals and ref_y_vals:
            ref_x = sum(ref_x_vals) / len(ref_x_vals)
            ref_y = sum(ref_y_vals) / len(ref_y_vals)
            lines.append(f'\t\t\t\t\tCorrectionReferenceX = {ref_x:.6f},')
            lines.append(f'\t\t\t\t\tCorrectionReferenceY = {ref_y:.6f},')
        if mask_blocks:
            lines.append('\t\t\t\t\tCorrectionMasks = {')
            lines.extend(mask_blocks)
            lines.append('\t\t\t\t\t},')
        lines.append('\t\t\t\t},')

        corrections_lua.setdefault(bucket, []).append('\n'.join(lines))

def xmp_to_lrtemplate(xmp_data, internal_name=None):
    # parse xml and find the crs properties
    root = ET.fromstring(xmp_data)
    # find the Description element (namespace-agnostic)
    desc = None
    for elem in root.iter():
        if _localname(elem.tag) == "Description":
            desc = elem
            break
    if desc is None:
        return ""

    # Elements that are complex/structural containers (masks, looks, point colors, etc.)
    # rather than simple scalar settings. These are skipped since they don't map to
    # simple "key = value" lrtemplate settings entries; MaskGroupBasedCorrections is
    # handled separately below since it does need to be converted.
    STRUCTURAL_ELEMENTS = {
        "PointColors", "LensBlur", "MaskGroupBasedCorrections", "Look",
        "ShortName", "SortName", "Description", "Group",
    }
    # Tone curves are stored as nested <rdf:Seq><rdf:li>x, y</rdf:li>...</rdf:Seq>
    TONE_CURVE_ELEMENTS = {
        "ToneCurvePV2012", "ToneCurvePV2012Red", "ToneCurvePV2012Green", "ToneCurvePV2012Blue",
    }
    # rdf:Description also carries a lot of *preset metadata* attributes (catalog
    # bookkeeping: id/version/compat info, "Supports*" capability flags, camera/
    # copyright info, as-shot white balance, etc.). These are not real Develop
    # settings and are never present in genuine .lrtemplate "settings" tables -
    # including them adds bogus keys (some even non-boolean-safe "True"/"False"
    # strings) that Lightroom does not expect, which contributes to the preset
    # not working correctly.
    EXCLUDE_ATTRS = {
        "about", "PresetType", "Cluster", "UUID", "SupportsAmount2", "SupportsAmount",
        "SupportsColor", "SupportsMonochrome", "SupportsHighDynamicRange",
        "SupportsNormalDynamicRange", "SupportsSceneReferred", "SupportsOutputReferred",
        "RequiresRGBTables", "CameraModelRestriction", "Copyright", "ContactInfo",
        "Version", "CompatibleVersion", "HDREditMode", "OverrideLookVignette",
        "HasSettings", "AsShotTemperature", "AsShotTint",
    }

    props = {}

    # Most Camera Raw settings (WhiteBalance, Exposure2012, Contrast2012, ...) are stored
    # as XML *attributes* on rdf:Description, not as child elements, so read those first.
    for attr_name, attr_value in desc.attrib.items():
        key = _localname(attr_name)
        if key in EXCLUDE_ATTRS:
            continue
        props[key] = attr_value or ""

    # A few settings (Name, ToneCurvePV2012*, etc.) are stored as nested child elements.
    preset_name = None
    corrections_lua = {}  # bucket_name -> list[str] of Lua table blocks
    for child in desc:
        key = _localname(child.tag)
        if key == "MaskGroupBasedCorrections":
            _collect_mask_corrections(child, corrections_lua)
            continue
        if key in STRUCTURAL_ELEMENTS:
            continue
        if key in TONE_CURVE_ELEMENTS:
            # each <rdf:li> holds a "x, y" pair; flatten into a single list of numbers
            numbers = []
            for li in child.iter():
                if _localname(li.tag) == "li" and li.text and li.text.strip():
                    numbers.extend(p.strip() for p in li.text.split(',') if p.strip())
            props[key] = ' '.join(numbers)
        elif key == "Name":
            # <crs:Name><rdf:Alt><rdf:li xml:lang="x-default">SUNSET</rdf:li></rdf:Alt></crs:Name>
            # This is the preset's display name, not a Develop setting - it belongs
            # in the top-level "title"/"internalName" fields, not the settings table.
            for li in child.iter():
                if _localname(li.tag) == "li" and li.text and li.text.strip():
                    preset_name = li.text.strip()
                    break
        else:
            text = (child.text or "").strip()
            if text:
                props[key] = text

    # Genuine .lrtemplate files always declare which Develop panels are "on" via
    # Enable* flags. .xmp presets don't carry these flags explicitly (Lightroom
    # infers "on" for every panel that has non-default values), so without adding
    # them here the resulting template applies little/nothing when loaded, even
    # though the raw slider values are technically present.
    props.setdefault("EnableCalibration", "true")
    props.setdefault("EnableDetail", "true")
    props.setdefault("EnableEffects", "true")
    props.setdefault("EnableLensCorrections", "true")
    props.setdefault("EnableSplitToning", "true")
    if props.get("ConvertToGrayscale", "").lower() == "true":
        props.setdefault("EnableGrayscaleMix", "true")
    else:
        props.setdefault("EnableColorAdjustments", "true")
    for bucket in ("GradientBasedCorrections", "CircularGradientBasedCorrections", "PaintBasedCorrections"):
        if bucket in corrections_lua:
            props.setdefault(f"Enable{bucket}", "true")

    # preserve the order similar to lrtemplate_to_xmp settings keys
    keys_order = [
        "WhiteBalance","Sharpness","ColorNoiseReduction","ConvertToGrayscale","ProcessVersion",
        "CameraProfile","ToneCurveName2012","Exposure2012","Contrast2012","Highlights2012",
        "Shadows2012","Whites2012","Blacks2012","Clarity2012","Dehaze","AutoLateralCA",
        "BlueHue","BlueSaturation","ChromaticAberrationB","ChromaticAberrationR","GreenHue",
        "GreenSaturation","RedHue","RedSaturation","ShadowTint","VignetteAmount",
        "EnableCalibration","EnableColorAdjustments","EnableDetail","EnableEffects","EnableSplitToning",
        "Saturation","HueAdjustmentRed","HueAdjustmentOrange","HueAdjustmentYellow","HueAdjustmentGreen",
        "HueAdjustmentAqua","HueAdjustmentBlue","HueAdjustmentPurple","HueAdjustmentMagenta",
        "SaturationAdjustmentRed","SaturationAdjustmentOrange","SaturationAdjustmentYellow",
        "SaturationAdjustmentGreen","SaturationAdjustmentAqua","SaturationAdjustmentBlue",
        "SaturationAdjustmentPurple","SaturationAdjustmentMagenta","LuminanceAdjustmentRed",
        "LuminanceAdjustmentOrange","LuminanceAdjustmentYellow","LuminanceAdjustmentGreen",
        "LuminanceAdjustmentAqua","LuminanceAdjustmentBlue","LuminanceAdjustmentPurple",
        "LuminanceAdjustmentMagenta","ToneCurvePV2012","ToneCurvePV2012Red","ToneCurvePV2012Green",
        "ToneCurvePV2012Blue","PostCropVignetteFeather","PostCropVignetteMidpoint","PostCropVignetteRoundness",
        "PostCropVignetteStyle","SharpenDetail","SharpenEdgeMasking","SharpenRadius","GrainAmount",
        "GrainFrequency","GrainSize","SplitToningBalance","SplitToningHighlightHue",
        "SplitToningHighlightSaturation","SplitToningShadowHue","SplitToningShadowSaturation",
        "IncrementalTemperature","IncrementalTint","LuminanceNoiseReductionContrast",
        "LuminanceNoiseReductionDetail","ColorNoiseReductionDetail","ColorNoiseReductionSmoothness",
        "ParametricDarks","ParametricLights","ParametricShadowSplit","ParametricMidtoneSplit",
        "ParametricHighlightSplit","Vibrance"
    ]

    # Build settings lines in Lua table format (key = value,)
    settings_lines = []
    for k in keys_order:
        if k in props:
            lr_val = _format_lr_value(k, props[k])
            if lr_val != '':
                settings_lines.append(f'\t\t\t{ k } = { lr_val },')

    # If there are any properties that weren't in keys_order, append them at end
    for k, v in props.items():
        if k not in keys_order:
            lr_val = _format_lr_value(k, v)
            settings_lines.append(f'\t\t\t{ k } = { lr_val },')

    # Append local-adjustment (mask-based) correction buckets as nested Lua tables
    for bucket, blocks in corrections_lua.items():
        inner = '\n'.join(blocks)
        settings_lines.append(f'\t\t\t{bucket} = {{\n{inner}\n\t\t\t}},')

    settings_block = '\n'.join(settings_lines)

    # Generate GUIDs
    id_guid = str(uuid.uuid4()).upper()
    value_uuid = str(uuid.uuid4()).upper()

    # internalName in real templates holds the preset's original <crs:Name> (often
    # differs from the file name, e.g. "Crunchy B&W - I.P." vs file
    # "B&W Crunchy Blacks - I.P."); title mirrors the file name passed in.
    internal = preset_name or internal_name or id_guid
    title = internal_name or preset_name or id_guid

    # Build final lrtemplate content matching Lightroom's structure
    lrtemplate = (
f's = {{\n'
f'\tid = "{id_guid}",\n'
f'\tinternalName = "{internal}",\n'
f'\ttitle = "{title}",\n'
f'\ttype = "Develop",\n'
f'\tvalue = {{\n'
f'\t\tsettings = {{\n'
f'{settings_block}\n'
f'\t\t}},\n'
f'\t\tuuid = "{value_uuid}",\n'
f'\t}},\n'
f'\tversion = 0,\n'
f'}}\n'
    )

    return lrtemplate
# --- end new helpers ---

def main():
    parser = argparse.ArgumentParser(description="Convert between .xmp and .lrtemplate files.")
    parser.add_argument('--xmp-dir', '-d', default='.', help='Directory containing .xmp files (default: current directory)')
    args = parser.parse_args()
    input_dir = args.xmp_dir

    # Convert .xmp -> .lrtemplate
    for filepath in glob.glob(os.path.join(input_dir, "*.xmp")):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            base = os.path.splitext(os.path.basename(filepath))[0]
            lr_content = xmp_to_lrtemplate(content, internal_name=base)
            lr_filepath = os.path.join(input_dir, base + ".lrtemplate")
            with open(lr_filepath, 'w', encoding='utf-8') as lr_file:
                lr_file.write(lr_content)

    # # (Optional) keep original .lrtemplate -> .xmp behavior (operates in same directory)
    # for filepath in glob.glob(os.path.join(input_dir, "*.lrtemplate")):
    #     with open(filepath, 'r', encoding='utf-8') as file:
    #         content = file.read()
    #         xmp_content = lrtemplate_to_xmp(content)
    #         xmp_filepath = os.path.join(input_dir, os.path.splitext(os.path.basename(filepath))[0] + ".xmp")
    #         with open(xmp_filepath, 'w', encoding='utf-8') as xmp_file:
    #             xmp_file.write(xmp_content)
    #         zip_file(xmp_filepath)  # Archive the XMP file

if __name__ == "__main__":
    main()
