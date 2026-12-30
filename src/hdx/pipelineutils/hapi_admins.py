from hdx.location.adminlevel import AdminLevel


def complete_admins(
    admins: list[AdminLevel],
    countryiso3: str,
    provider_adm_names: list,
    adm_codes: list,
    adm_names: list,
    fuzzy_match: bool = True,
) -> tuple[int, list[str]]:
    """Use information from adm_codes to populate adm_names and from
    provider_adm_names to populate adm_codes with output of the admin level
    and warnings for unknown and mismatched p-codes. All provided lists
    should be of the same length.

    Args:
        admins: List of AdminLevel objects
        countryiso3: Country ISO3 code
        provider_adm_names: List of provider adm names
        adm_codes: List of adm codes
        adm_names: List of adm names
        fuzzy_match: Whether to use fuzzy matching. Default is True.

    Returns:
        Admin level and warnings
    """

    warnings = []
    child = None
    adm_level = len(provider_adm_names)

    def check_unknown_pcode(level: int, adm_code: str, pcode: str) -> str:
        admin = admins[level]
        ambiguous_pcodes = admin.get_ambiguous_pcodes(countryiso3, adm_code)
        legacy_pcode = admin.get_untranslatable_legacy_pcode(countryiso3, adm_code)
        if ambiguous_pcodes:
            problem = f"PCode ambiguous {adm_code} ({' or '.join(ambiguous_pcodes)})"
        elif legacy_pcode:
            problem = f"PCode untranslatable {adm_code} (legacy {legacy_pcode})"
        else:
            problem = f"PCode unknown {adm_code}"
        if pcode:
            warnings.append(f"{problem}->{pcode} ({warntxt})")
            return pcode
        else:
            warnings.append(f"{problem}->''")
            return ""

    def get_current_pcode(level: int, code: str) -> str | None:
        # Current p-code for a current or legacy p-code, otherwise None
        if not code:
            return None
        if code in admins[level].pcodes:
            return code
        return admins[level].convert_admin_pcode_length(countryiso3, code)

    def get_pcode_from_names(level: int) -> str | None:
        # Exact matching only, so that a wrong parent does not scope the
        # child lookup to the wrong area
        pcode = None
        for j in range(level + 1):
            current_pcode = get_current_pcode(j, adm_codes[j])
            if current_pcode:
                pcode = current_pcode
            elif provider_adm_names[j]:
                pcode, _ = admins[j].get_pcode(
                    countryiso3,
                    provider_adm_names[j],
                    parent=pcode,
                    fuzzy_match=False,
                )
            else:
                pcode = None
        return pcode

    for i, provider_adm_name in reversed(list(enumerate(provider_adm_names))):
        adm_code = adm_codes[i]
        parent = admins[i].pcode_to_parent.get(
            get_current_pcode(i, adm_code) or adm_code
        )
        if not parent and i > 0:
            parent = (
                get_current_pcode(i - 1, adm_codes[i - 1])
                or get_pcode_from_names(i - 1)
                or ""
            )
        if not provider_adm_name:
            provider_adm_name = ""
            provider_adm_names[i] = ""
        if child:
            pcode = admins[i + 1].pcode_to_parent.get(child)
            warntxt = "parent"
        elif provider_adm_name:
            pcode, _ = admins[i].get_pcode(
                countryiso3,
                provider_adm_name,
                parent=parent,
                fuzzy_match=fuzzy_match,
            )
            warntxt = f"provider_adm{i + 1}_name"
        else:
            pcode = None
        if adm_code:
            if adm_code not in admins[i].pcodes:
                if admins[i].looks_like_pcode(adm_code):
                    adj_adm_code = admins[i].convert_admin_pcode_length(
                        countryiso3, adm_code, parent=parent
                    )
                    if adj_adm_code:
                        is_legacy = admins[i].get_pcode_from_legacy(
                            countryiso3, adm_code
                        )
                        if not is_legacy:
                            warnings.append(f"PCode length {adm_code}->{adj_adm_code}")
                        adm_code = adj_adm_code
                    else:
                        adm_code = check_unknown_pcode(i, adm_code, pcode)
                else:
                    adm_code = check_unknown_pcode(i, adm_code, pcode)
            if pcode and adm_code != pcode:
                if child:
                    warnings.append(f"PCode mismatch {adm_code}->{pcode} ({warntxt})")
                    adm_code = pcode
                else:
                    warnings.append(f"PCode mismatch {adm_code} != {provider_adm_name}")
        elif pcode:
            adm_code = pcode
        else:
            adm_code = ""
        adm_codes[i] = adm_code
        if adm_code:
            adm_names[i] = admins[i].pcode_to_name.get(adm_code, "")
            child = adm_code
        else:
            adm_names[i] = ""
            if provider_adm_name == "":
                adm_level -= 1
    return adm_level, warnings


def pad_admins(
    provider_adm_names: list[str],
    adm_codes: list[str],
    adm_names: list[str],
    adm_level: int = 2,
) -> None:
    """Pad lists to size given in adm_level adding as many "" as needed.

    Args:
        provider_adm_names: List of provider adm names
        adm_codes: List of adm codes
        adm_names: List of adm names
        adm_level: Admin level to which to pad. Default is 2.

    Returns:
        Admin level and warnings
    """

    for i in range(len(provider_adm_names), adm_level):
        provider_adm_names.append("")
        adm_codes.append("")
        adm_names.append("")
