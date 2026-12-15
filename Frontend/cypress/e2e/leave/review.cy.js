const EMAIL = "test@example.com";
const WACHTWOORD = "test1!";

//de seeddata bevat geen team met een manager, dus de twee review-endpoints
//worden gestubd. Zo zijn de tests onafhankelijk van wat er in de database staat
//we moeten ff de seeders aanpassen
const AANVRAGEN = [
  {
    id: 101,
    employee_name: "Anna de Vries",
    leave_type: "holiday",
    start_date: "2030-03-18T00:00:00+01:00",
    end_date: "2030-03-20T00:00:00+01:00",
    workdays: 3,
    comment: "Skivakantie met familie",
    status: "pending",
  },
  {
    id: 102,
    employee_name: "Bram Jansen",
    leave_type: "holiday",
    start_date: "2030-06-10T00:00:00+02:00",
    end_date: "2030-06-10T00:00:00+02:00",
    workdays: 1,
    comment: null,
    status: "pending",
  },
];

const LIJST = "/leaves/review/";
const BEOORDEEL = { method: "PATCH", pathname: "/leaves/*/review/" };

const openReview = (aanvragen = AANVRAGEN) => {
  cy.intercept("GET", LIJST, { statusCode: 200, body: aanvragen }).as(
    "haalAanvragen",
  );

  cy.visit("/verlof/beoordelen");
  cy.wait("@haalAanvragen");
  cy.contains("h1", "Verlof beoordelen").should("be.visible");
};

//een rij in de lijst, op basis van de naam van de werknemer
const rij = (naam) => cy.contains("li", naam);

describe("verlof beoordelen", () => {
  beforeEach(() => {
    cy.login(EMAIL, WACHTWOORD);
  });

  describe("De lijst met aanvragen", () => {
    it("toont de openstaande aanvragen met type, aantal dagen en toelichting", () => {
      openReview();

      cy.contains("Openstaande aanvragen (2)").should("be.visible");

      rij("Anna de Vries")
        .should("contain", "Vakantie")
        .and("contain", "3 dagen")
        .and("contain", "Skivakantie met familie");

      rij("Bram Jansen").should("contain", "1 dag").and("not.contain", "1 dagen");
    });

    it("toont een melding als er niets te beoordelen is", () => {
      openReview([]);

      cy.contains("Openstaande aanvragen (0)").should("be.visible");
      cy.contains("Er zijn geen aanvragen om te beoordelen.").should(
        "be.visible",
      );
      cy.get("li").should("not.exist");
    });

    it("toont een foutmelding als de aanvragen niet geladen kunnen worden", () => {
      cy.intercept("GET", LIJST, { statusCode: 500, body: {} }).as(
        "haalAanvragen",
      );

      cy.visit("/verlof/beoordelen");
      cy.wait("@haalAanvragen");

      cy.get('[role="alert"]')
        .should("be.visible")
        .and("contain", "Aanvragen konden niet worden geladen.");
    });
  });

  describe("Een aanvraag goedkeuren", () => {
    it("stuurt 'accepted' naar de backend en haalt de aanvraag uit de lijst", () => {
      cy.intercept(BEOORDEEL, (req) => {
        req.reply({ ...AANVRAGEN[0], status: "accepted" });
      }).as("beoordeel");

      openReview();

      rij("Anna de Vries").contains("button", "Goedkeuren").click();

      cy.wait("@beoordeel").then(({ request, response }) => {
        expect(request.url).to.include("/leaves/101/review/");
        expect(request.body).to.deep.equal({ status: "accepted" });
        expect(response.statusCode).to.eq(200);
      });

      cy.contains("Anna de Vries").should("not.exist");
      cy.contains("Bram Jansen").should("be.visible");
      cy.contains("Openstaande aanvragen (1)").should("be.visible");
    });
  });

  describe("Een aanvraag afwijzen", () => {
    it("stuurt 'rejected' naar de backend en haalt de aanvraag uit de lijst", () => {
      cy.intercept(BEOORDEEL, (req) => {
        req.reply({ ...AANVRAGEN[1], status: "rejected" });
      }).as("beoordeel");

      openReview();

      rij("Bram Jansen").contains("button", "Afwijzen").click();

      cy.wait("@beoordeel").then(({ request }) => {
        expect(request.url).to.include("/leaves/102/review/");
        expect(request.body).to.deep.equal({ status: "rejected" });
      });

      cy.contains("Bram Jansen").should("not.exist");
      cy.contains("Anna de Vries").should("be.visible");
      cy.contains("Openstaande aanvragen (1)").should("be.visible");
    });

    it("toont na het beoordelen van alles de lege melding", () => {
      cy.intercept(BEOORDEEL, { statusCode: 200, body: {} }).as("beoordeel");

      openReview();

      rij("Anna de Vries").contains("button", "Afwijzen").click();
      cy.wait("@beoordeel");
      rij("Bram Jansen").contains("button", "Goedkeuren").click();
      cy.wait("@beoordeel");

      cy.contains("Er zijn geen aanvragen om te beoordelen.").should(
        "be.visible",
      );
    });
  });

  describe("Als beoordelen mislukt", () => {
    it("toont de fout van de backend en laat de aanvraag staan", () => {
      cy.intercept(BEOORDEEL, {
        statusCode: 403,
        body: { detail: "Je bent niet de manager van deze werknemer." },
      }).as("beoordeel");

      openReview();

      rij("Anna de Vries").contains("button", "Goedkeuren").click();
      cy.wait("@beoordeel").its("response.statusCode").should("eq", 403);

      cy.get('[role="alert"]')
        .should("be.visible")
        .and("contain", "Je bent niet de manager van deze werknemer.");

      rij("Anna de Vries").should("be.visible");
      cy.contains("Openstaande aanvragen (2)").should("be.visible");
    });

    it("toont de melding als de aanvraag al beoordeeld is", () => {
      cy.intercept(BEOORDEEL, {
        statusCode: 409,
        body: { detail: "Deze aanvraag is al beoordeeld." },
      }).as("beoordeel");

      openReview();

      rij("Bram Jansen").contains("button", "Afwijzen").click();
      cy.wait("@beoordeel");

      cy.get('[role="alert"]').should(
        "contain",
        "Deze aanvraag is al beoordeeld.",
      );
      rij("Bram Jansen").should("be.visible");
    });
  });

  describe("De kalender", () => {
    it("springt naar de startdatum van de aangeklikte aanvraag", () => {
      openReview();

      rij("Anna de Vries").click();
      cy.contains(/maart 2030/i).should("be.visible");

      rij("Bram Jansen").click();
      cy.contains(/juni 2030/i).should("be.visible");
    });

    it("blijft op dezelfde maand als je een knop in de rij gebruikt", () => {
      cy.intercept(BEOORDEEL, { statusCode: 200, body: {} }).as("beoordeel");
      openReview();

      rij("Anna de Vries").click();
      cy.contains(/maart 2030/i).should("be.visible");

      //de knoppen mogen de rijselectie niet triggeren
      rij("Bram Jansen").contains("button", "Goedkeuren").click();
      cy.wait("@beoordeel");

      cy.contains(/maart 2030/i).should("be.visible");
      cy.contains(/juni 2030/i).should("not.exist");
    });
  });

  describe("Navigatie en toegang", () => {
    it("opent de pagina via de zijbalk", () => {
      //op smalle schermen is het label in de zijbalk verborgen
      cy.viewport(1280, 800);
      cy.intercept("GET", LIJST, { statusCode: 200, body: [] }).as(
        "haalAanvragen",
      );

      cy.visit("/dashboard");
      cy.get("aside").contains("a", "Verlof beoordelen").click();

      cy.url().should("include", "/verlof/beoordelen");
      cy.contains("h1", "Verlof beoordelen").should("be.visible");
    });

    it("stuurt je naar de loginpagina als je niet bent ingelogd", () => {
      openReview();

      cy.contains("button", "Uitloggen").click();
      cy.url().should("include", "/login");

      cy.visit("/verlof/beoordelen");
      cy.url().should("include", "/login");
    });
  });
});
