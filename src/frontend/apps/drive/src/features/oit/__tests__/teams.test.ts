import { Access } from "@/features/drivers/types";

import {
  getTeamId,
  isTeam,
  searchTeams,
  teamToUser,
  withTeamsAsUsers,
} from "../teams";

jest.mock("@/features/api/fetchApi", () => ({ fetchAPI: jest.fn() }));

const teams = [
  { id: "oit-infra-admins", name: "Équipe infrastructure" },
  { id: "oit-board", name: "Bureau" },
];

describe("teams", () => {
  it("turns a group into a user and back", () => {
    const user = teamToUser(teams[0], "Groupe");

    expect(user.full_name).toBe("Équipe infrastructure");
    expect(user.email).toBe("Groupe");
    // The share window reads id === email as an invitation by email
    expect(user.id).not.toBe(user.email);
    expect(isTeam(user)).toBe(true);
    expect(getTeamId(user)).toBe("oit-infra-admins");
    expect(isTeam({ id: "b7c2f2a0-0000-4000-8000-000000000000" })).toBe(false);
  });

  it.each([
    ["equipe", ["oit-infra-admins"]],
    ["INFRA équ", ["oit-infra-admins"]],
    ["oit", ["oit-infra-admins", "oit-board"]],
    ["nobody", []],
    ["  ", []],
  ])("searches %p", (query, expected) => {
    expect(searchTeams(teams, query).map(({ id }) => id)).toEqual(expected);
  });

  it("gives a user to the accesses of the groups only", () => {
    const person = { id: "1", user: { id: "u1" }, team: "" };
    const known = { id: "2", user: null, team: "oit-board" };
    const unknown = { id: "3", user: null, team: "gone" };

    const result = withTeamsAsUsers(
      [person, known, unknown] as unknown as Access[],
      teams,
      "Groupe",
    );

    expect(result[0]).toBe(person);
    expect(result[1].user.full_name).toBe("Bureau");
    expect(result[2].user.full_name).toBe("gone");
  });
});
