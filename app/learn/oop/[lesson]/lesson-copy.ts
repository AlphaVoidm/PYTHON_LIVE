export const OOP_COPY: Record<
  string,
  { objectives: string[]; prerequisites: { label: string; detail: string }[] }
> = {
  "classes-and-instances": {
    objectives: [
      "Create classes whose __init__ binds per-instance state, and explain what self is",
      "Tell class attributes from instance attributes, and avoid the shared-mutable-class-attribute bug",
      "Use properties to validate writes instead of exposing raw attributes",
    ],
    prerequisites: [
      { label: "Module 01", detail: "Names, objects and mutation" },
      { label: "Module 05", detail: "Functions and scope" },
    ],
  },
  "dataclasses-and-dunders": {
    objectives: [
      "Replace boilerplate __init__/__repr__/__eq__ with @dataclass",
      "Read the dunder protocol as the hooks behind built-in syntax (len, +, ==, in)",
      "Choose frozen/eq/order/slots options deliberately and keep hashing consistent",
    ],
    prerequisites: [{ label: "Lesson 9.1", detail: "Classes and instances" }],
  },
  "composition-and-protocols": {
    objectives: [
      "Prefer composition over inheritance when behaviour must be assembled",
      "Use inheritance and super() correctly, including cooperative __init__ chains",
      "Design to typing.Protocol so unrelated classes can satisfy one interface",
    ],
    prerequisites: [{ label: "Lesson 9.2", detail: "Dataclasses and dunders" }],
  },
};
