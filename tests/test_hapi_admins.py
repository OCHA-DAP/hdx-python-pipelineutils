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
        assert warnings == [
            "PCode converted AF0102->AFG.001.002",
            "PCode converted AF01->AFG.001",
        ]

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
        assert warnings == ["PCode converted AF01->AFG.001"]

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
            "PCode converted SO2401->SOM.014.001",
            "PCode converted SO25->SOM.015",
            "PCode mismatch SOM.015->SOM.014 (parent)",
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
            "PCode converted NG036013->NGA.036.013",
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
