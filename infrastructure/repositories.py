from infrastructure.models import CompanyModel


class CompanyRepository:
    def __init__(self, session):
        self.session = session

    def list(self):
        return self.session.query(CompanyModel).order_by(CompanyModel.name).all()

    def get(self, company_id: int):
        return self.session.get(CompanyModel, company_id)

    def create(self, name: str, tax_identifier: str | None):
        company = CompanyModel(name=name, tax_identifier=tax_identifier or None)
        self.session.add(company)
        self.session.flush()
        return company
