import deepMerge from "deepmerge";
import type { Resource } from "i18next";

import { IS_OIT } from "./brand";

const additions: Resource = {
  "en-us": {
    translation: {
      oit: {
        team: "Group",
        apps: { label: "Apps", drive: "Files", meet: "Video calls" },
        meeting: {
          start: "Start a meeting",
          created: "Your meeting is open in a new tab.",
          blocked: "Your meeting is ready.",
          join: "Join",
          copy: "Copy the link",
          copied: "Link copied. Send it to the people you invite.",
          failed: "The meeting could not be created. Try again in a moment.",
          first_time:
            "Open the video call app once to sign in, then try again.",
          open_app: "Open it",
        },
      },
    },
  },
  "fr-fr": {
    translation: {
      oit: {
        team: "Groupe",
        apps: { label: "Applications", drive: "Fichiers", meet: "Visio" },
        meeting: {
          start: "Démarrer une réunion",
          created: "Votre réunion est ouverte dans un nouvel onglet.",
          blocked: "Votre réunion est prête.",
          join: "Rejoindre",
          copy: "Copier le lien",
          copied: "Lien copié. Envoyez-le aux personnes que vous invitez.",
          failed:
            "La réunion n'a pas pu être créée. Réessayez dans un instant.",
          first_time:
            "Ouvrez une première fois l'application de visio pour vous connecter, puis réessayez.",
          open_app: "L'ouvrir",
        },
      },
    },
  },
  "nl-nl": {
    translation: {
      oit: {
        team: "Groep",
        apps: {
          label: "Applicaties",
          drive: "Bestanden",
          meet: "Videogesprekken",
        },
        meeting: {
          start: "Een vergadering starten",
          created: "Uw vergadering is geopend in een nieuw tabblad.",
          blocked: "Uw vergadering is klaar.",
          join: "Deelnemen",
          copy: "De link kopiëren",
          copied: "Link gekopieerd. Stuur hem naar de mensen die u uitnodigt.",
          failed:
            "De vergadering kon niet worden aangemaakt. Probeer het zo opnieuw.",
          first_time:
            "Open de app voor videogesprekken één keer om in te loggen en probeer het opnieuw.",
          open_app: "Openen",
        },
      },
    },
  },
};

/** Texts that name the application or speak of the French State. */
const brand: Resource = {
  "en-us": {
    translation: {
      app_title: "Drive OIT",
      app_description: "Files of the Tunisian Engineers Order",
      home: {
        title: "OIT files, in one place",
        subtitle:
          "Store, find and share the documents of the Tunisian Engineers Order with your team. Files are stored in Tunisia.",
      },
      release_notes: { labels: { app_name: "What is new in Drive OIT" } },
    },
  },
  "fr-fr": {
    translation: {
      app_title: "Drive OIT",
      app_description: "Fichiers de l'Ordre des Ingénieurs Tunisiens",
      home: {
        title: "Les fichiers de l'OIT, au même endroit",
        subtitle:
          "Rangez, retrouvez et partagez les documents de l'Ordre des Ingénieurs Tunisiens avec votre équipe. Les fichiers sont conservés en Tunisie.",
      },
      release_notes: { labels: { app_name: "Nouveautés de Drive OIT" } },
    },
  },
  "nl-nl": {
    translation: {
      app_title: "Drive OIT",
      app_description: "Bestanden van de Orde van Tunesische Ingenieurs",
      home: {
        title: "De bestanden van OIT op één plek",
        subtitle:
          "Bewaar, vind en deel de documenten van de Orde van Tunesische Ingenieurs met uw team. De bestanden worden in Tunesië bewaard.",
      },
      release_notes: { labels: { app_name: "Nieuw in Drive OIT" } },
    },
  },
};

export const withOitTranslations = (resources: Resource): Resource =>
  deepMerge.all<Resource>([resources, additions, IS_OIT ? brand : {}]);
