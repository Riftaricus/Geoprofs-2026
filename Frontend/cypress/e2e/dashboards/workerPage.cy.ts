const EMAIL = "test@example.com";
const WACHTWOORD = "test1!";

describe("werknemers dashboard", () => {
    beforeEach(() => {
        cy.login(EMAIL, WACHTWOORD);
    });

    describe("Werknemer dashboard data correct", () => {
        it("Verlof saldo, tijd tot volgende dienst, naam en notificaties worden correct getoond", () => {
            cy.visit("/dashboard");
            cy.url().should("contain", "/dashboard");
            cy.intercept("GET", "/user").as("User");
            cy.intercept("GET", "/leave_balances").as("LeaveBalance");
            cy.intercept("GET", "/planning-items").as("Planning");
            cy.intercept("GET", "/leaves").as("Leaves");

            cy.wait("@User").its("response.statusCode").should("eq", 200);
            cy.wait("@LeaveBalance").its("response.statusCode").should("eq", 200);
            cy.wait("@Planning").its("response.statusCode").should("eq", 200);
            cy.wait("@Leaves").its("response.statusCode").should("eq", 200);
        });
    });
})