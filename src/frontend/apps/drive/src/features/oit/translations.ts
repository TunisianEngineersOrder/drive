import deepMerge from "deepmerge";
import type { Resource } from "i18next";

import { IS_OIT } from "./brand";

const additions: Resource = {
  "en-us": { translation: { oit: { team: "Group" } } },
  "fr-fr": { translation: { oit: { team: "Groupe" } } },
  "nl-nl": { translation: { oit: { team: "Groep" } } },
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
