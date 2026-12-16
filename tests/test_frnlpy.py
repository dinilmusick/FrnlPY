from frnlpy import AccessibilityContract, ComponentDefinition, FrontendFacade, ValidationEngine


def test_frnlpy_parity():
    facade = FrontendFacade()
    a11y = AccessibilityContract(role="button", label="Save")
    assert a11y.validate() is True
    facade.registry.register(ComponentDefinition(name="SaveBtn", accessibility=a11y))
    assert facade.registry.has("SaveBtn")
    assert facade.registry.list_names() == ["SaveBtn"]
    facade.router.register("/home/", "HomeView")
    assert facade.router.navigate("/home") == "HomeView"
    assert facade.router.current() == "/home"
    assert facade.themes.set_theme("dark") is True
    assert facade.themes.token("bg") == "#111111"
    seen = []
    facade.store.subscribe(lambda s: seen.append(s.get("count")))
    facade.store.set("count", 1)
    assert seen == [1]
    assert facade.store.snapshot() == {"count": 1}
    facade.session.mount("SaveBtn")
    assert "SaveBtn" in facade.session.mounted
    assert ValidationEngine.validate_field("bad", {"required": True, "email": True}) == ["email"]
    assert ValidationEngine.validate_field("a@b.com", {"required": True, "email": True}) == []
