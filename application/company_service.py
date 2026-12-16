from domain.rules import validate_company_name


class CompanyService:
    def __init__(self, repository):
        self.repository = repository

    def list_companies(self):
        return self.repository.list()

    def create_company(self, name: str, tax_identifier: str = ""):
        normalized_name = validate_company_name(name)
        existing = self.repository.list()
        if any(item.name.casefold() == normalized_name.casefold() for item in existing):
            raise ValueError("La empresa ya está registrada.")
        return self.repository.create(normalized_name, tax_identifier.strip())
