import {
  Button,
  DropdownMenu,
  Icon,
  useDropdownMenu,
} from "@gouvfr-lasuite/ui-components";
import { Folder, Meet } from "@gouvfr-lasuite/ui-components/icons";
import { useTranslation } from "react-i18next";

import { useConfig } from "@/features/config/ConfigProvider";
import { listApps, THIS_APP } from "./apps";

/** Go to the other applications of the instance. */
export const AppsMenu = () => {
  const { t } = useTranslation();
  const { config } = useConfig();
  const { isOpen, setIsOpen } = useDropdownMenu();

  // An application without a name here is shown by its identifier.
  const known: Record<string, { label: string; icon: React.ReactNode }> = {
    drive: { label: t("oit.apps.drive"), icon: <Folder /> },
    meet: { label: t("oit.apps.meet"), icon: <Meet /> },
  };

  return (
    <DropdownMenu
      isOpen={isOpen}
      onOpenChange={setIsOpen}
      options={listApps(config?.OIT_APPS).map(({ id, url }) => ({
        label: known[id]?.label ?? id,
        icon: known[id]?.icon,
        isChecked: id === THIS_APP,
        callback: () => {
          if (id !== THIS_APP) {
            window.open(url, "_blank", "noopener");
          }
        },
      }))}
    >
      <Button
        variant="tertiary"
        color="neutral"
        icon={<Icon name="apps" />}
        aria-label={t("oit.apps.label")}
        title={t("oit.apps.label")}
        onClick={() => setIsOpen(!isOpen)}
      />
    </DropdownMenu>
  );
};
