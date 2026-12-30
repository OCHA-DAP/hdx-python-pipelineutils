from hdx.location.adminlevel import AdminLevel

from hdx.pipelineutils.hapi_admins import (
    complete_admins,
    pad_admins,
)
from hdx.pipelineutils.reader import Read


class TestAdmins:
    def test_complete_admins(self, configuration):
        countryiso3 = "AFG"
        admins = []
        reader = Read.get_reader("hdx")
        for i in range(2):
            admin = AdminLevel(admin_level=i + 1, retriever=reader)
            admin.setup_from_url(countryiso3s=(countryiso3,))
            admin.load_legacy_pcodes()
            admin.load_legacy_pcode_formats()
            admins.append(admin)

        provider_adm_names = ["", ""]
        adm_codes = ["", ""]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["", ""]
        assert adm_names == ["", ""]
        assert adm_level == 0
        assert warnings == []

        provider_adm_names = ["Kabul", ""]
        adm_codes = ["AFG.001", ""]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", ""]
        assert adm_names == ["Kabul", ""]
        assert adm_level == 1
        assert warnings == []

        provider_adm_names = ["Kabul", ""]
        adm_codes = ["AFG.001", "AF010X"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", ""]
        assert adm_names == ["Kabul", ""]
        assert adm_level == 1
        assert warnings == ["PCode unknown AF010X->''"]

        provider_adm_names = ["Kabal", "Paghman"]
        adm_codes = ["AFG.001", "AFG.001.002"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == []

        provider_adm_names = ["Ghazni", "Qara Bagh"]
        adm_codes = ["AFG.011", "AFG.011.011"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.011", "AFG.011.011"]
        assert adm_names == ["Ghazni", "Qarabagh"]
        assert adm_level == 2
        assert warnings == []

        # There are two Qara Baghs!
        provider_adm_names = ["Kabul", "Qara Bagh"]
        adm_codes = ["AFG.001", "AFG.001.014"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.014"]
        assert adm_names == ["Kabul", "Qarabagh"]
        assert adm_level == 2
        assert warnings == []

        provider_adm_names = ["Kabul", "Qara Bagh"]
        adm_codes = ["AFG.001", ""]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.014"]
        assert adm_names == ["Kabul", "Qarabagh"]
        assert adm_level == 2
        assert warnings == []

        provider_adm_names = ["Kabul", "Qara Bagh"]
        adm_codes = ["", ""]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.014"]
        assert adm_names == ["Kabul", "Qarabagh"]
        assert adm_level == 2
        assert warnings == []

        provider_adm_names = ["Kabal", "Paghman"]
        adm_codes = ["AFG.001", ""]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == []

        provider_adm_names = ["Kabul", "Paghman"]
        adm_codes = ["AFG.001", "AF01XX"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == ["PCode unknown AF01XX->AFG.001.002 (provider_adm2_name)"]

        provider_adm_names = ["Kabul", "Paghman"]
        adm_codes = ["", "AFG.001.002"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == []

        provider_adm_names = ["Kabul", "Paghman"]
        adm_codes = ["AF0X", "AFG.001.002"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == ["PCode unknown AF0X->AFG.001 (parent)"]

        provider_adm_names = ["Kabul", ""]
        adm_codes = ["AFG.001", "AFG.001.002"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert provider_adm_names == ["Kabul", ""]
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == []

        provider_adm_names = ["Kabul", None]
        adm_codes = ["AFG.001", None]
        adm_names = [None, None]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", ""]
        assert adm_names == ["Kabul", ""]
        assert adm_level == 1
        assert warnings == []

        provider_adm_names = ["Kabul", "Paghman"]
        adm_codes = ["AFG.002", "AFG.001.002"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == ["PCode mismatch AFG.002->AFG.001 (parent)"]

        provider_adm_names = ["Kabul", "Paghman"]
        adm_codes = ["AFG.001", "AFG.001.003"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert provider_adm_names == ["Kabul", "Paghman"]
        assert adm_codes == ["AFG.001", "AFG.001.003"]
        assert adm_names == ["Kabul", "Chahar Asyab"]
        assert adm_level == 2
        assert warnings == ["PCode mismatch AFG.001.003 != Paghman"]

        provider_adm_names = ["Kabal", "Paghman"]
        adm_codes = ["AFG.001", "AFG0102"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == ["PCode length AFG0102->AFG.001.002"]

        provider_adm_names = ["Kabal", "Paghman"]
        adm_codes = ["AFG.001", "AFG9999"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == ["PCode unknown AFG9999->AFG.001.002 (provider_adm2_name)"]

    def test_complete_admins_legacy(self, configuration):
        countryiso3 = "AFG"
        admins = []
        reader = Read.get_reader("hdx")
        for i in range(2):
            admin = AdminLevel(admin_level=i + 1, retriever=reader)
            admin.setup_from_url(countryiso3s=(countryiso3,))
            admin.load_legacy_pcodes()
            admin.load_legacy_pcode_formats()
            admins.append(admin)

        provider_adm_names = ["Kabul", "Paghman"]
        adm_codes = ["AF01", "AF0102"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.002"]
        assert adm_names == ["Kabul", "Paghman"]
        assert adm_level == 2
        assert warnings == []

        # Legacy parent code scopes the name lookup of the child
        provider_adm_names = ["Kabul", "Qarabagh"]
        adm_codes = ["AF01", ""]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["AFG.001", "AFG.001.014"]
        assert adm_names == ["Kabul", "Qarabagh"]
        assert adm_level == 2
        assert warnings == []

    def test_complete_admins_legacy_parent_mismatch(self, configuration):
        countryiso3 = "SOM"
        admins = []
        reader = Read.get_reader("hdx")
        for i in range(2):
            admin = AdminLevel(admin_level=i + 1, retriever=reader)
            admin.setup_from_url(countryiso3s=(countryiso3,))
            admin.load_legacy_pcodes()
            admin.load_legacy_pcode_formats()
            admins.append(admin)

        # Legacy admin2 SO2401 (Baydhaba) is in SO24 (Bay), not SO25 (Bakool)
        provider_adm_names = ["Bakool", "Baydhaba"]
        adm_codes = ["SO25", "SO2401"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["SOM.014", "SOM.014.001"]
        assert adm_names == ["Bay", "Baydhaba"]
        assert adm_level == 2
        assert warnings == [
            "PCode mismatch SOM.015->SOM.014 (parent)",
        ]

    def test_complete_admins_legacy_wrong_parent_code(self, configuration):
        # The legacy admin2 code gives the parent, so the name is looked up
        # under the right parent although the admin1 code is wrong
        cases = [
            (
                "MLI",
                ["Tombouctou", "Diré"],
                ["ML11", "ML0603"],
                ["MLI.006", "MLI.006.003"],
                ["PCode mismatch MLI.011->MLI.006 (parent)"],
            ),
            (
                "MOZ",
                ["Cabo Delgado", "Palma"],
                ["MZ01", "MZ0202"],
                ["MOZ.002", "MOZ.002.002"],
                [
                    "PCode mismatch MOZ.002.002 != Palma",
                    "PCode mismatch MOZ.001->MOZ.002 (parent)",
                ],
            ),
            (
                "SOM",
                ["Middle Shabelle", "Heliwa"],
                ["SO21", "SO2209"],
                ["SOM.012", "SOM.012.009"],
                [
                    "PCode mismatch SOM.012.009 != Heliwa",
                    "PCode mismatch SOM.011->SOM.012 (parent)",
                ],
            ),
        ]
        reader = Read.get_reader("hdx")
        for countryiso3, names, codes, expected_codes, expected_warnings in cases:
            admins = []
            for i in range(2):
                admin = AdminLevel(admin_level=i + 1, retriever=reader)
                admin.setup_from_url(countryiso3s=(countryiso3,))
                admin.load_legacy_pcodes()
                admin.load_legacy_pcode_formats()
                admins.append(admin)
            adm_codes = list(codes)
            adm_names = ["", ""]
            _, warnings = complete_admins(
                admins, countryiso3, list(names), adm_codes, adm_names
            )
            assert adm_codes == expected_codes
            assert warnings == expected_warnings

    def test_complete_admins_ambiguous_undotted(self, configuration):
        # These codes could be new p-codes without dots or legacy p-codes with a
        # different country code eg. COL005001 is COL.005.001 (Tunja) or
        # CO05001 (Medellín, COL.001.001)
        cases = [
            # admin1 name gives the parent, which decides the admin2 code
            (
                "COL",
                ["Boyacá", ""],
                ["COL005", "COL005001"],
                ["COL.005", "COL.005.001"],
                [
                    "PCode length COL005001->COL.005.001",
                    "PCode ambiguous COL005 (COL.001 or COL.005)->COL.005 (parent)",
                ],
            ),
            (
                "COL",
                ["Antioquia", ""],
                ["COL005", "COL005001"],
                ["COL.001", "COL.001.001"],
                [
                    "PCode length COL005001->COL.001.001",
                    "PCode ambiguous COL005 (COL.001 or COL.005)->COL.001 (parent)",
                ],
            ),
            # both readings have the same parent, so the admin2 name decides
            (
                "AFG",
                ["Balkh", "Shortepa"],
                ["AFG.021", "AFG021011"],
                ["AFG.021", "AFG.021.011"],
                [
                    "PCode ambiguous AFG021011 (AFG.021.010 or AFG.021.011)->AFG.021.011 (provider_adm2_name)"
                ],
            ),
            # nothing decides
            (
                "AFG",
                ["", ""],
                ["AFG.021", "AFG021011"],
                ["AFG.021", ""],
                ["PCode ambiguous AFG021011 (AFG.021.010 or AFG.021.011)->''"],
            ),
        ]
        reader = Read.get_reader("hdx")
        for countryiso3, names, codes, expected_codes, expected_warnings in cases:
            admins = []
            for i in range(2):
                admin = AdminLevel(admin_level=i + 1, retriever=reader)
                admin.setup_from_url(countryiso3s=(countryiso3,))
                admin.load_legacy_pcodes()
                admin.load_legacy_pcode_formats()
                admins.append(admin)
            adm_codes = list(codes)
            _, warnings = complete_admins(
                admins, countryiso3, list(names), adm_codes, ["", ""]
            )
            assert adm_codes == expected_codes
            assert warnings == expected_warnings

    def test_complete_admins_untranslatable_legacy(self, configuration):
        # Legacy p-codes missing from the Legacy P-Code column. DZA001 is legacy
        # DZ001 (Adrar, now DZA.005), not DZA.001 (Ouled Djellal) without dots
        cases = [
            (
                "DZA",
                ["Adrar", ""],
                ["DZA001", ""],
                ["DZA.005", ""],
                [
                    "PCode untranslatable DZA001 (legacy DZ001)->DZA.005 (provider_adm1_name)"
                ],
            ),
            (
                "DZA",
                ["", ""],
                ["DZA001", ""],
                ["", ""],
                ["PCode untranslatable DZA001 (legacy DZ001)->''"],
            ),
            # exact legacy p-code
            (
                "EGY",
                ["", ""],
                ["", "EG0119"],
                ["", ""],
                ["PCode untranslatable EG0119 (legacy EG0119)->''"],
            ),
            # the admin1 p-code decides that this is a new p-code without dots
            (
                "EGY",
                ["", ""],
                ["EGY.001", "EGY001001"],
                ["EGY.001", "EGY.001.001"],
                ["PCode length EGY001001->EGY.001.001"],
            ),
        ]
        reader = Read.get_reader("hdx")
        for countryiso3, names, codes, expected_codes, expected_warnings in cases:
            admins = []
            for i in range(2):
                admin = AdminLevel(admin_level=i + 1, retriever=reader)
                admin.setup_from_url(countryiso3s=(countryiso3,))
                admin.load_legacy_pcodes()
                admin.load_legacy_pcode_formats()
                admins.append(admin)
            adm_codes = list(codes)
            _, warnings = complete_admins(
                admins, countryiso3, list(names), adm_codes, ["", ""]
            )
            assert adm_codes == expected_codes
            assert warnings == expected_warnings

    def test_complete_admins_unresolved_parent(self, configuration):
        # Qarabagh is in both Kabul and Ghazni, so it is not matched if the
        # admin1 p-code cannot be resolved. Paghman is only in Kabul
        cases = [
            (
                ["Kabal", "Qarabagh"],
                ["AF99", ""],
                ["AFG.001", ""],
                [
                    "Name unmatched Qarabagh (unresolved parent AF99)",
                    "PCode unknown AF99->AFG.001 (provider_adm1_name)",
                ],
            ),
            (
                ["", "Qarabagh"],
                ["AF0X", ""],
                ["", ""],
                [
                    "Name unmatched Qarabagh (unresolved parent AF0X)",
                    "PCode unknown AF0X->''",
                ],
            ),
            (
                ["", "Paghman"],
                ["AF0X", ""],
                ["AFG.001", "AFG.001.002"],
                ["PCode unknown AF0X->AFG.001 (parent)"],
            ),
            # only exact names are matched
            (
                ["", "Paghmann"],
                ["AF0X", ""],
                ["", ""],
                [
                    "Name unmatched Paghmann (unresolved parent AF0X)",
                    "PCode unknown AF0X->''",
                ],
            ),
        ]
        countryiso3 = "AFG"
        admins = []
        reader = Read.get_reader("hdx")
        for i in range(2):
            admin = AdminLevel(admin_level=i + 1, retriever=reader)
            admin.setup_from_url(countryiso3s=(countryiso3,))
            admin.load_legacy_pcodes()
            admin.load_legacy_pcode_formats()
            admins.append(admin)
        for names, codes, expected_codes, expected_warnings in cases:
            adm_codes = list(codes)
            _, warnings = complete_admins(
                admins, countryiso3, list(names), adm_codes, ["", ""]
            )
            assert adm_codes == expected_codes
            assert warnings == expected_warnings

    def test_complete_admins_undotted_disagrees_with_name(self):
        # Burundi went from 18 provinces to 5. BDI005002 was Bukinanyana in Cibitoke,
        # but is Gishubi in Gitega if read as a new p-code without dots
        countryiso3 = "BDI"
        units = [
            ("1", "BDI.002", "BI2", "Bujumbura", "BDI"),
            ("1", "BDI.005", "BI5", "Gitega", "BDI"),
            ("2", "BDI.002.002", "BI202", "Bukinanyana", "BDI.002"),
            ("2", "BDI.005.002", "BI502", "Gishubi", "BDI.005"),
            ("2", "BDI.005.006", "BI506", "Muramvya", "BDI.005"),
        ]
        rows = [
            {
                "Location": countryiso3,
                "Admin Level": level,
                "P-Code": pcode,
                "Legacy P-Code": legacy_pcode,
                "Name": name,
                "Parent P-Code": parent,
            }
            for level, pcode, legacy_pcode, name, parent in units
        ]

        def get_admins(mappings):
            admins = []
            for i in range(2):
                admin = AdminLevel({"admin_name_mappings": mappings}, admin_level=i + 1)
                admin.setup_from_iterable(rows)
                admins.append(admin)
            return admins

        rejected_admin1 = "PCode rejected BDI005 (BDI.005 is Gitega)"
        cases = [
            # the name is unique so it is used instead
            (
                ["Cibitoke", "Bukinanyana"],
                ["BDI005", "BDI005002"],
                ["BDI.002", "BDI.002.002"],
                [
                    "PCode rejected BDI005002 (BDI.005.002 is Gishubi)->BDI.002.002 (provider_adm2_name)",
                    f"{rejected_admin1}->BDI.002 (parent)",
                ],
            ),
            # Rugombo no longer exists
            (
                ["Cibitoke", "Rugombo"],
                ["BDI005", "BDI005006"],
                ["", ""],
                [
                    "PCode rejected BDI005006 (BDI.005.006 is Muramvya)->''",
                    f"{rejected_admin1}->''",
                ],
            ),
            # no admin2 name, but the admin1 name disagrees
            (
                ["Cibitoke", ""],
                ["BDI005", "BDI005002"],
                ["", ""],
                [
                    "PCode rejected BDI005002 (BDI.005.002 is Gishubi)->''",
                    f"{rejected_admin1}->''",
                ],
            ),
            # names agree
            (
                ["GITEGA", "Gishubi"],
                ["BDI005", "BDI005002"],
                ["BDI.005", "BDI.005.002"],
                [
                    "PCode length BDI005002->BDI.005.002",
                    "PCode length BDI005->BDI.005",
                ],
            ),
            # no names to check
            (
                ["", ""],
                ["BDI005", "BDI005002"],
                ["", ""],
                [
                    "PCode rejected BDI005002 (BDI.005.002 is Gishubi)->''",
                    f"{rejected_admin1}->''",
                ],
            ),
            (
                ["", ""],
                ["BI5", "BDI.005.002"],
                ["BDI.005", "BDI.005.002"],
                [],
            ),
            # dotted and legacy p-codes are not checked
            (
                ["Cibitoke", "Other"],
                ["BI5", "BDI.005.002"],
                ["BDI.005", "BDI.005.002"],
                [],
            ),
        ]
        admins = get_admins({})
        for names, codes, expected_codes, expected_warnings in cases:
            adm_codes = list(codes)
            _, warnings = complete_admins(
                admins,
                countryiso3,
                list(names),
                adm_codes,
                ["", ""],
                fuzzy_match=False,
            )
            assert adm_codes == expected_codes
            assert warnings == expected_warnings

        # a mapped name agrees whether mapped to a current or legacy p-code
        for pcode in ("BDI.005", "BI5"):
            adm_codes = ["BDI005", ""]
            _, warnings = complete_admins(
                get_admins({"BDI|Kitega": pcode}),
                countryiso3,
                ["Kitega", ""],
                adm_codes,
                ["", ""],
            )
            assert adm_codes == ["BDI.005", ""]
            assert warnings == ["PCode length BDI005->BDI.005"]

    def test_complete_admins_three_levels_ambiguous(self, configuration):
        # COL005001 is COL.005.001 or COL.001.001 (legacy CO05001). The admin1
        # p-code decides, which scopes the lookup of the admin3 name
        countryiso3 = "COL"
        admins = []
        reader = Read.get_reader("hdx")
        for i in range(2):
            admin = AdminLevel(admin_level=i + 1, retriever=reader)
            admin.setup_from_url(countryiso3s=(countryiso3,))
            admin.load_legacy_pcodes()
            admin.load_legacy_pcode_formats()
            admins.append(admin)
        admin = AdminLevel(admin_level=3)
        admin.setup_from_iterable(
            [
                {
                    "Location": countryiso3,
                    "Admin Level": "3",
                    "P-Code": f"{parent}.001",
                    "Name": "Centro",
                    "Parent P-Code": parent,
                }
                for parent in ("COL.005.001", "COL.009.001")
            ]
        )
        admins.append(admin)

        adm_codes = ["COL.005", "COL005001", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, ["", "", "Centro"], adm_codes, ["", "", ""]
        )
        assert adm_codes == ["COL.005", "COL.005.001", "COL.005.001.001"]
        assert adm_level == 3
        assert warnings == ["PCode length COL005001->COL.005.001"]

        # Centro is repeated. The unresolved admin1 p-code still applies if there
        # is no information for admin2
        adm_codes = ["CO0X", "", ""]
        _, warnings = complete_admins(
            admins, countryiso3, ["", "", "Centro"], adm_codes, ["", "", ""]
        )
        assert adm_codes == ["", "", ""]
        assert warnings == [
            "Name unmatched Centro (unresolved parent CO0X)",
            "PCode unknown CO0X->''",
        ]

    def test_complete_admins_length_parent_mismatch(self, configuration):
        countryiso3 = "NGA"
        admins = []
        reader = Read.get_reader("hdx")
        for i in range(2):
            admin = AdminLevel(admin_level=i + 1, retriever=reader)
            admin.setup_from_url(countryiso3s=(countryiso3,))
            admin.load_legacy_pcodes()
            admin.load_legacy_pcode_formats()
            admins.append(admin)

        # NG036013 (Nguru) is in NG036 (Yobe), not NGA008 (Borno)
        provider_adm_names = ["Borno", "Nguru"]
        adm_codes = ["NGA008", "NG036013"]
        adm_names = ["", ""]
        adm_level, warnings = complete_admins(
            admins, countryiso3, provider_adm_names, adm_codes, adm_names
        )
        assert adm_codes == ["NGA.036", "NGA.036.013"]
        assert adm_names == ["Yobe", "Nguru"]
        assert adm_level == 2
        assert warnings == [
            "PCode length NGA008->NGA.008",
            "PCode mismatch NGA.008->NGA.036 (parent)",
        ]

    def test_pad_admins(self):
        provider_adm_names = ["Kabul", "Paghman"]
        adm_codes = ["AF01", "AF0102"]
        adm_names = ["", ""]
        pad_admins(provider_adm_names, adm_codes, adm_names, 3)
        assert provider_adm_names == ["Kabul", "Paghman", ""]
        assert adm_codes == ["AF01", "AF0102", ""]
        assert adm_names == ["", "", ""]

        provider_adm_names = ["Kabul"]
        adm_codes = ["AF01"]
        adm_names = [""]
        pad_admins(provider_adm_names, adm_codes, adm_names)
        assert provider_adm_names == ["Kabul", ""]
        assert adm_codes == ["AF01", ""]
        assert adm_names == ["", ""]

        provider_adm_names = []
        adm_codes = []
        adm_names = []
        pad_admins(provider_adm_names, adm_codes, adm_names)
        assert provider_adm_names == ["", ""]
        assert adm_codes == ["", ""]
        assert adm_names == ["", ""]

        provider_adm_names = ["Kabul", "Paghman"]
        adm_codes = ["AF01", "AF0102"]
        adm_names = ["", ""]
        pad_admins(provider_adm_names, adm_codes, adm_names, 1)
        assert provider_adm_names == ["Kabul", "Paghman"]
        assert adm_codes == ["AF01", "AF0102"]
        assert adm_names == ["", ""]

        provider_adm_names = ["Kabul", "Paghman"]
        adm_codes = ["AF01", "AF0102"]
        adm_names = ["", ""]
        pad_admins(provider_adm_names, adm_codes, adm_names, 2)
        assert provider_adm_names == ["Kabul", "Paghman"]
        assert adm_codes == ["AF01", "AF0102"]
        assert adm_names == ["", ""]
