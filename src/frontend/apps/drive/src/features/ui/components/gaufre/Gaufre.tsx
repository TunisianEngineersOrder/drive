import { LaGaufreV2 } from "@gouvfr-lasuite/ui-components";
import {
  removeQuotes,
  useCunninghamTheme,
} from "../../cunningham/useCunninghamTheme";
import { useConfig } from "@/features/config/ConfigProvider";
import { useAppContext } from "@/pages/_app";
import { AppsMenu } from "@/features/oit/AppsMenu";
import { listApps } from "@/features/oit/apps";

export const Gaufre = () => {
  const { config } = useConfig();
  const { theme: themeName } = useAppContext();
  const hideGaufre = config?.FRONTEND_HIDE_GAUFRE;
  const theme = useCunninghamTheme();
  const widgetPath = removeQuotes(theme.components.gaufre.widgetPath);
  const apiUrl = removeQuotes(theme.components.gaufre.apiUrl);

  // OIT: our own menu, when the instance names its applications
  if (listApps(config?.OIT_APPS).length) {
    return <AppsMenu />;
  }

  if (hideGaufre) {
    return null;
  }

  return (
    <LaGaufreV2
      widgetPath={widgetPath}
      apiUrl={apiUrl}
      showMoreLimit={themeName.includes("anct") ? 100 : 6}
    />
  );
};
