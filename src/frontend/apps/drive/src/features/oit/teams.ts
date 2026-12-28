import { useQuery } from "@tanstack/react-query";

import { fetchAPI } from "@/features/api/fetchApi";
import { Access, User } from "@/features/drivers/types";

/**
 * The share window only knows people. A group is shown there as a person whose
 * id starts with this prefix, and turned back into a group when it is saved.
 */
const TEAM_PREFIX = "team:";

export type Team = { id: string; name: string };

export const isTeam = (user: Pick<User, "id">) =>
  user.id.startsWith(TEAM_PREFIX);

export const getTeamId = (user: Pick<User, "id">) =>
  user.id.slice(TEAM_PREFIX.length);

/** `label` takes the place of the email, to tell groups from people. */
export const teamToUser = (team: Team, label: string): User => ({
  id: `${TEAM_PREFIX}${team.id}`,
  full_name: team.name,
  short_name: team.name,
  email: label,
  language: "",
});

/** Give the accesses of the groups a user, so that they can be displayed. */
export const withTeamsAsUsers = (
  accesses: Access[],
  teams: Team[],
  label: string,
): Access[] =>
  accesses.map((access) => {
    if (access.user || !access.team) {
      return access;
    }
    const team = teams.find(({ id }) => id === access.team);
    return {
      ...access,
      user: teamToUser(team ?? { id: access.team, name: access.team }, label),
    };
  });

const normalize = (value: string) =>
  value
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase();

/** Every word of the search must be in the name or the identifier of the group. */
export const searchTeams = (teams: Team[], query: string): Team[] => {
  const words = normalize(query).split(/\s+/).filter(Boolean);
  if (!words.length) {
    return [];
  }
  return teams.filter(({ id, name }) => {
    const text = normalize(`${name} ${id}`);
    return words.every((word) => text.includes(word));
  });
};

export const useTeams = (enabled: boolean) =>
  useQuery<Team[]>({
    queryKey: ["oit", "teams"],
    queryFn: async () => (await fetchAPI("oit/teams/")).json(),
    enabled,
    staleTime: 5 * 60 * 1000,
    // Without the groups, sharing with people still works
    meta: { noGlobalError: true },
  });
