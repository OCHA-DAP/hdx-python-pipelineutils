from hdx.location.adminlevel import AdminLevel
from hdx.utilities.text import normalise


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

    If the code of the parent cannot be resolved, a name is only matched if it is
    exact and unique in the country. Otherwise, there is a warning.

    A current p-code without dots eg. BDI005002 is only accepted if it agrees with
    the name in the row, since it can be from an older set of p-codes. If the row has
    no names, it is only accepted if the row has the current p-code of its parent.

    Call load_legacy_pcodes and load_legacy_pcode_formats on each AdminLevel
    object first. Otherwise, legacy p-codes that have no translation or need their
    length repaired can be read as the wrong current p-code.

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
        rejected_pcode = get_rejected_pcode(level, adm_code)
        if ambiguous_pcodes:
            problem = f"PCode ambiguous {adm_code} ({' or '.join(ambiguous_pcodes)})"
        elif legacy_pcode:
            problem = f"PCode untranslatable {adm_code} (legacy {legacy_pcode})"
        elif rejected_pcode:
            rejected_name = admin.pcode_to_name[rejected_pcode]
            problem = f"PCode rejected {adm_code} ({rejected_pcode} is {rejected_name})"
        else:
            problem = f"PCode unknown {adm_code}"
        if pcode:
            warnings.append(f"{problem}->{pcode} ({warntxt})")
            return pcode
        else:
            warnings.append(f"{problem}->''")
            return ""

    def get_rejected_pcode(level: int, code: str) -> str | None:
        # The p-code that a code without dots reads as if the row's names disagree
        if not code or "." in code:
            return None
        admin = admins[level]
        pcode = admin.convert_new_pcode(countryiso3, code)
        if not pcode or admin.get_pcode_from_legacy(countryiso3, code):
            return None
        name = provider_adm_names[level]
        if not name:
            if not any(provider_adm_names):
                # Only a current p-code of the parent can confirm it
                parent = admin.pcode_to_parent.get(pcode)
                if level > 0 and adm_codes[level - 1] == parent:
                    return None
                return pcode
            # No name to check so rely on the parent's
            if level > 0 and get_rejected_pcode(level - 1, adm_codes[level - 1]):
                return pcode
            return None
        if normalise(name) == normalise(admin.pcode_to_name[pcode]):
            return None
        mapped_pcode = admin.get_name_mapped_pcode(
            countryiso3, name, admin.pcode_to_parent.get(pcode)
        )
        if mapped_pcode and pcode in (
            mapped_pcode,
            admin.get_pcode_from_legacy(countryiso3, mapped_pcode),
        ):
            return None
        return pcode

    def convert_code(level: int, code: str, parent: str | None) -> str | None:
        pcode = admins[level].convert_admin_pcode_length(
            countryiso3, code, parent=parent
        )
        if pcode and pcode == get_rejected_pcode(level, code):
            return None
        return pcode

    def get_current_pcode(
        level: int, code: str, parent: str | None = None
    ) -> str | None:
        # Current p-code for a current or legacy p-code, otherwise None. parent
        # decides between the readings of an ambiguous p-code
        if not code:
            return None
        if code in admins[level].pcode_to_name:
            return code
        return convert_code(level, code, parent)

    def is_unresolved(level: int, parent: str | None) -> bool:
        # Whether the parent of the given level is a code that is not a p-code
        return bool(
            level > 0 and parent and parent not in admins[level - 1].pcode_to_name
        )

    def get_pcode_from_name(
        level: int, name: str, parent: str | None, fuzzy_match: bool
    ) -> str | None:
        pcode, _ = admins[level].get_pcode(
            countryiso3, name, parent=parent, fuzzy_match=fuzzy_match
        )
        if pcode or not is_unresolved(level, parent):
            return pcode
        # The parent does not say which place is meant if the name is repeated
        mapped_pcode = admins[level].get_name_mapped_pcode(countryiso3, name, None)
        if mapped_pcode:
            if mapped_pcode in admins[level].pcode_to_name:
                return mapped_pcode
            return admins[level].convert_admin_pcode_length(countryiso3, mapped_pcode)
        normalised_name = normalise(name)
        parents = admins[level].name_parent_to_pcode.get(countryiso3, {})
        matches = [x[normalised_name] for x in parents.values() if normalised_name in x]
        return matches[0] if len(matches) == 1 else None

    def get_pcode_from_names(level: int) -> str | None:
        # Exact matching only, so that a wrong parent does not scope the
        # child lookup to the wrong area. An unresolved code is returned as is
        # (see is_unresolved)
        pcode = None
        for j in range(level + 1):
            current_pcode = get_current_pcode(j, adm_codes[j], parent=pcode)
            if not current_pcode and provider_adm_names[j]:
                current_pcode = get_pcode_from_name(
                    j, provider_adm_names[j], pcode, False
                )
            if current_pcode or adm_codes[j] or not is_unresolved(j, pcode):
                pcode = current_pcode or adm_codes[j]
        return pcode

    for i, provider_adm_name in reversed(list(enumerate(provider_adm_names))):
        adm_code = adm_codes[i]
        parent = admins[i].pcode_to_parent.get(
            get_current_pcode(i, adm_code) or adm_code
        )
        if not parent and i > 0:
            parent = get_pcode_from_names(i - 1) or ""
        if not provider_adm_name:
            provider_adm_name = ""
            provider_adm_names[i] = ""
        if child:
            pcode = admins[i + 1].pcode_to_parent.get(child)
            warntxt = "parent"
        elif provider_adm_name:
            pcode = get_pcode_from_name(i, provider_adm_name, parent, fuzzy_match)
            warntxt = f"provider_adm{i + 1}_name"
            if not pcode and not adm_code and is_unresolved(i, parent):
                warnings.append(
                    f"Name unmatched {provider_adm_name} (unresolved parent {parent})"
                )
        else:
            pcode = None
        if adm_code:
            if adm_code not in admins[i].pcode_to_name:
                if admins[i].looks_like_pcode(adm_code):
                    adj_adm_code = convert_code(i, adm_code, parent)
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
