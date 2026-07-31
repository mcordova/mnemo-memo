from app.syllabifier import analyze, syllabify


def test_becado():
    assert syllabify("becado") == ["be", "ca", "do"]
    assert analyze("becado").initials == "BCD"
    assert analyze("becado").stress_index == 1


def test_elefante():
    assert syllabify("elefante") == ["e", "le", "fan", "te"]
    assert analyze("elefante").initials == "ELFT"
    assert analyze("elefante").stress_index == 2


def test_murcielago():
    assert syllabify("murciélago") == ["mur", "cié", "la", "go"]
    assert analyze("murciélago").initials == "MCLG"
    assert analyze("murciélago").stress_index == 1


def test_digraphs_stick_together():
    assert syllabify("caballo") == ["ca", "ba", "llo"]
    assert syllabify("perro") == ["pe", "rro"]
    assert syllabify("hacha") == ["ha", "cha"]
    assert analyze("caballo").initials == "CBL"


def test_tilde_breaks_diphthong():
    assert syllabify("país") == ["pa", "ís"]
    assert syllabify("día") == ["dí", "a"]
    assert syllabify("raúl") == ["ra", "úl"]


def test_tilde_on_strong_does_not_break():
    assert syllabify("cantáis") == ["can", "táis"]
    assert syllabify("cambiáis") == ["cam", "biáis"]


def test_allowed_onsets():
    assert syllabify("atleta") == ["a", "tle", "ta"]
    assert syllabify("libro") == ["li", "bro"]
    assert syllabify("abrir") == ["a", "brir"]


def test_clusters_split():
    assert syllabify("espejo") == ["es", "pe", "jo"]
    assert syllabify("instar") == ["ins", "tar"]
    assert syllabify("abstracto") == ["abs", "trac", "to"]
    assert syllabify("transporte") == ["trans", "por", "te"]


def test_three_cluster_with_onset():
    assert syllabify("siempre") == ["siem", "pre"]
    assert syllabify("hincha") == ["hin", "cha"]


def test_y_rules():
    assert syllabify("yate") == ["ya", "te"]
    assert syllabify("leyes") == ["le", "yes"]
    assert syllabify("rey") == ["rey"]
    assert syllabify("buey") == ["buey"]
    assert syllabify("mayor") == ["ma", "yor"]


def test_h_between_vowels():
    assert syllabify("ahora") == ["a", "ho", "ra"]
    assert syllabify("ahí") == ["a", "hí"]


def test_u_diaeresis():
    assert syllabify("cigüeña") == ["ci", "güe", "ña"]
    assert syllabify("pingüino") == ["pin", "güi", "no"]


def test_initial_cluster():
    assert syllabify("psicología") == ["psi", "co", "lo", "gí", "a"]
    assert syllabify("mnemotecnia") == ["mne", "mo", "tec", "nia"]


def test_stress_aguda():
    assert analyze("camión").stress_index == 1
    assert analyze("camion").stress_index == 0


def test_no_vowels_raises():
    try:
        syllabify("krkw")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
