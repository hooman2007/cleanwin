"""French and Spanish text for the CleanWin interface."""

_ROWS = r"""
subtitle|Gérer les applications Windows|Gestion de aplicaciones de Windows
search|Rechercher une application, un éditeur ou un paquet…|Buscar aplicaciones, editores o paquetes…
all|Toutes les applis|Todas las apps
appx|AppX / Microsoft Store|AppX / Microsoft Store
desktop|Applications de bureau|Aplicaciones de escritorio
refresh|Actualiser|Actualizar
scope|Portée de la suppression AppX :|Ámbito de eliminación de AppX:
current|Ce compte uniquement|Solo esta cuenta
all_accounts|Tous les comptes et nouveaux profils|Todas las cuentas y perfiles nuevos
remove|Supprimer l’application sélectionnée|Eliminar la aplicación seleccionada
uninstall|Désinstaller l’application sélectionnée|Desinstalar la aplicación seleccionada
name|Application|Aplicación
type|Type|Tipo
version|Version|Versión
publisher|Éditeur|Editor
installed_for|Installée pour|Instalada para
loading|Analyse des applications installées…|Buscando aplicaciones instaladas…
found|Applications trouvées : {count}|Aplicaciones encontradas: {count}
empty|Aucune application ne correspond à ce filtre.|No hay aplicaciones que coincidan con este filtro.
appx_type|AppX / Microsoft Store|AppX / Microsoft Store
desktop_type|Bureau|Escritorio
this_user|Ce compte|Esta cuenta
all_users|Tous les utilisateurs|Todos los usuarios
not_removable|Aucun programme de désinstallation n’est enregistré. Utilisez les paramètres Windows.|No hay un desinstalador registrado. Usa Configuración de Windows.
confirm_appx|Supprimer {name} de ce compte Windows ? Les autres comptes et les nouveaux profils ne seront pas modifiés.|¿Eliminar {name} de esta cuenta de Windows? Las demás cuentas y los perfiles nuevos no se modificarán.
confirm_desktop|Lancer le programme de désinstallation de {name} ? Il peut demander une confirmation ou des droits d’administrateur.|¿Iniciar el desinstalador de {name}? Puede pedir confirmación o permisos de administrador.
confirm_all|Vérifiez les paquets exacts de {name}. Confirmer la suppression de tous les comptes et de l’image Windows active ?|Revisa los paquetes exactos de {name}. ¿Confirmar la eliminación de todas las cuentas y de la imagen activa de Windows?
admin|La suppression AppX pour tous les comptes exige des droits d’administrateur. Relancez CleanWin en tant qu’administrateur.|Para eliminar AppX de todas las cuentas se requieren permisos de administrador. Reinicia CleanWin como administrador.
nothing|Aucun paquet exact trouvé. Aucun élément supprimé.|No se encontraron paquetes exactos. No se eliminó ningún elemento.
removed|Suppression terminée.|Eliminación completada.
restart|Suppression terminée. Un redémarrage de Windows peut être nécessaire.|Eliminación completada. Puede ser necesario reiniciar Windows.
failed|Impossible de supprimer l’application.|No se pudo eliminar la aplicación.
cancelled|Suppression annulée.|Eliminación cancelada.
operation|Attendez la fin de l’opération avant de fermer CleanWin.|Espera a que termine la operación antes de cerrar CleanWin.
overview|Vue d’ensemble|Resumen
overview_inventory|Inventaire des applications|Inventario de aplicaciones
overview_windows_tools|Outils Windows|Herramientas de Windows
cleanup_menu|Applis intégrées|Apps integradas
cleanup_sub|Sélectionnez les applications Windows, vérifiez les paquets exacts et confirmez la suppression.|Selecciona las aplicaciones de Windows, revisa los paquetes exactos y confirma la eliminación.
cleanup_search|Rechercher une application intégrée…|Buscar aplicaciones integradas…
select_all|Tout sélectionner|Seleccionar todo
selected_count|Sélection : {count}|Selección: {count}
catalog_remove|Supprimer la sélection|Eliminar selección
guide_menu|Guide d’utilisation|Guía de uso
guide_sub|Examiner et supprimer les applications Windows en toute sécurité.|Revisar y eliminar aplicaciones de Windows de forma segura.
guide_content|1. Dans Applis intégrées, sélectionnez les applications à supprimer.\n\n2. Vérifiez la liste avant de sélectionner toutes les applications.\n\n3. Choisissez Supprimer la sélection. CleanWin affiche les paquets installés et préinstallés correspondants.\n\n4. Vérifiez les paquets et confirmez. Cette opération exige des droits d’administrateur et s’applique à tous les comptes. Les paquets supprimés ne seront pas préinstallés pour les nouveaux profils.\n\n5. Dans Applis installées, filtrez les applications Microsoft Store ou les applications de bureau.|1. En Apps integradas, selecciona las aplicaciones que quieres eliminar.\n\n2. Revisa la lista antes de seleccionar todas las aplicaciones.\n\n3. Elige Eliminar selección. CleanWin muestra los paquetes instalados y aprovisionados que coinciden.\n\n4. Revisa los paquetes y confirma. La operación requiere permisos de administrador y afecta a todas las cuentas. Los paquetes eliminados no se instalarán en perfiles nuevos.\n\n5. En Apps instaladas, filtra las aplicaciones de Microsoft Store o las de escritorio.
apps_menu|Applis installées|Apps instaladas
appx_menu|Applis Windows|Apps de Windows
desktop_menu|Applis de bureau|Apps de escritorio
startup_menu|Démarrage|Inicio
storage_menu|Nettoyage|Limpieza
tools_menu|Outils|Herramientas
startup_action|Gérer les applications au démarrage|Gestionar aplicaciones de inicio
startup_description|Ouvrez les paramètres Windows pour gérer les applications au démarrage.|Abre Configuración de Windows para gestionar las aplicaciones de inicio.
storage_action|Ouvrir les paramètres de stockage|Abrir configuración de almacenamiento
storage_description|Examinez les fichiers temporaires et les catégories de stockage dans Windows.|Revisa los archivos temporales y las categorías de almacenamiento en Windows.
disk_cleanup_action|Lancer le nettoyage de disque|Ejecutar el Liberador de espacio
disk_cleanup_description|Ouvrez le nettoyage de disque de Windows et vérifiez ses options.|Abre el Liberador de espacio de Windows y revisa sus opciones.
task_manager_action|Ouvrir le Gestionnaire des tâches|Abrir el Administrador de tareas
task_manager_description|Examinez les processus et les performances dans le Gestionnaire des tâches.|Revisa los procesos y el rendimiento en el Administrador de tareas.
apps_settings_action|Paramètres des applications installées|Configuración de aplicaciones instaladas
apps_settings_description|Ouvrez les paramètres Windows des applications installées et des fonctionnalités facultatives.|Abre Configuración de Windows para ver aplicaciones instaladas y características opcionales.
update_action|Windows Update|Windows Update
update_description|Consultez les mises à jour et les redémarrages requis dans Windows Update.|Consulta las actualizaciones y los reinicios pendientes en Windows Update.
settings_menu|Paramètres|Configuración
about_menu|À propos|Acerca de
overview_sub|Vos applications installées en un seul endroit.|Todas tus aplicaciones instaladas en un solo lugar.
manage_title|Gérer vos applications|Gestionar tus aplicaciones
system_cleanup_title|Système et nettoyage|Sistema y limpieza
built_in_card|Applications intégrées|Aplicaciones integradas
built_in_card_desc|Consultez les applications Windows et vérifiez les paquets exacts avant de les supprimer.|Consulta las aplicaciones de Windows y revisa los paquetes exactos antes de eliminarlos.
installed_card|Applications installées|Aplicaciones instaladas
installed_card_desc|Recherchez et gérez les applications AppX et de bureau dans la même liste.|Busca y gestiona aplicaciones AppX y de escritorio en una sola lista.
startup_card|Démarrage|Inicio
startup_card_desc|Consultez les applications lancées au démarrage de Windows.|Consulta las aplicaciones que se ejecutan al iniciar Windows.
cleanup_card|Nettoyage|Limpieza
cleanup_card_desc|Consultez le stockage et lancez les outils de nettoyage Windows.|Consulta el almacenamiento y abre las herramientas de limpieza de Windows.
tools_card|Outils|Herramientas
tools_card_desc|Ouvrez les utilitaires et les paramètres de maintenance Windows.|Abre las utilidades y opciones de mantenimiento de Windows.
settings_card|Paramètres|Configuración
settings_card_desc|Choisissez la langue et la portée de suppression AppX par défaut.|Elige el idioma y el ámbito de eliminación de AppX predeterminado.
open_section|Ouvrir|Abrir
about_card_title|À propos de CleanWin|Acerca de CleanWin
about_card_description|Développeur : Hooman Moezzi Azimi|Desarrollador: Hooman Moezzi Azimi
about_card_action|À propos et contact|Información y contacto
safe_card_title|Actions sûres|Acciones seguras
safe_card_description|Vérifiez les paquets exacts avant de confirmer la suppression. Les outils de nettoyage Windows affichent leurs propres options.|Revisa los paquetes exactos antes de confirmar la eliminación. Las herramientas de limpieza de Windows muestran sus propias opciones.
total|Toutes les applis installées|Todas las apps instaladas
appx_count|Applis Windows / Store|Apps de Windows / Store
desktop_count|Applis de bureau|Apps de escritorio
language_title|Langue|Idioma
scope_setting_title|Portée de suppression AppX par défaut|Ámbito de eliminación de AppX predeterminado
scope_setting_note|Choisissez la portée par défaut. La suppression pour tous les comptes exige des droits d’administrateur et affiche les paquets exacts avant confirmation.|Elige el ámbito predeterminado. Eliminar para todas las cuentas requiere permisos de administrador y muestra los paquetes exactos antes de confirmar.
about_desc|CleanWin vous aide à examiner les applications Windows intégrées et à gérer les applications AppX et de bureau installées.|CleanWin te ayuda a revisar las aplicaciones integradas de Windows y a gestionar aplicaciones AppX y de escritorio.
developer_line|Développeur : Hooman Moezzi Azimi|Desarrollador: Hooman Moezzi Azimi
settings_sub|Personnalisez CleanWin et la suppression des applications Windows.|Personaliza CleanWin y la eliminación de aplicaciones de Windows.
about_sub|Version, objectif et informations sur l’application.|Versión, finalidad e información de la aplicación.
batch_confirm|Désinstaller les {count} applications sélectionnées ? Les applications du Store seront supprimées de ce compte uniquement.|¿Desinstalar las {count} aplicaciones seleccionadas? Las aplicaciones de Store se eliminarán solo de esta cuenta.
View|Affichage|Ver
Sort by|Trier par|Ordenar por
Total apps|applications|aplicaciones
Reported size|taille déclarée|tamaño declarado
Selected|sélectionnées|seleccionadas
Sum of estimated sizes reported by desktop installers.|Somme des tailles estimées déclarées par les programmes d’installation.|Suma de los tamaños estimados que declaran los instaladores.
Name (A–Z)|Nom (A–Z)|Nombre (A–Z)
Name (Z–A)|Nom (Z–A)|Nombre (Z–A)
Size (largest)|Taille décroissante|Mayor tamaño
Newest installed|Installations récentes|Instalación reciente
Preview|Aperçu|Vista previa
Safe Select|Sélection sûre|Selección segura
Select known built-in apps in this list|Sélectionner les applications intégrées connues de cette liste|Seleccionar las aplicaciones integradas conocidas de esta lista
Clear selection|Effacer la sélection|Borrar selección
App|Application|Aplicación
Status|État|Estado
Size|Taille|Tamaño
Installed On|Date d’installation|Fecha de instalación
Built-in|Intégrée|Integrada
Installed|Installée|Instalada
Installed Apps|Applications installées|Aplicaciones instaladas
Uninstall Selected|Désinstaller la sélection|Desinstalar selección
Installed for user accounts|Installés pour les comptes|Instalados para las cuentas
Provisioned for new accounts|Préinstallés pour les nouveaux comptes|Aprovisionados para cuentas nuevas
Removed|Supprimé|Eliminado
FAILED|Échec|Error
Microsoft cloud storage|Stockage en ligne Microsoft|Almacenamiento en la nube de Microsoft
Microsoft assistant|Assistant Microsoft|Asistente de Microsoft
Microsoft gaming app|Application de jeu Microsoft|Aplicación de juegos de Microsoft
3D modeling app|Application de modélisation 3D|Aplicación de modelado 3D
VR/AR portal|Portail de réalité virtuelle et augmentée|Portal de realidad virtual y aumentada
Microsoft chat app|Messagerie Microsoft|Aplicación de chat de Microsoft
Microsoft Office trial version|Version d’essai de Microsoft Office|Versión de prueba de Microsoft Office
Phone integration app|Application de liaison avec le téléphone|Aplicación de conexión con el teléfono
Music player app|Lecteur de musique|Reproductor de música
Media player app|Lecteur multimédia|Reproductor multimedia
3D model viewer|Visionneuse de modèles 3D|Visor de modelos 3D
Alarm and timer app|Alarmes et minuteries|Alarmas y temporizadores
Weather forecasting app|Application de prévisions météo|Aplicación de pronóstico del tiempo
Windows feedback app|Application de commentaires Windows|Aplicación de comentarios de Windows
Screenshot and editing app|Capture et retouche d’écran|Captura y edición de pantalla
Note taking app|Application de prise de notes|Aplicación de notas
Map and navigation app|Cartes et navigation|Mapas y navegación
Email client app|Client de messagerie|Cliente de correo electrónico
News app|Application d’actualités|Aplicación de noticias
Audio recording app|Enregistreur audio|Grabadora de audio
Contacts app|Carnet de contacts|Aplicación de contactos
Gaming overlay|Interface superposée de jeu|Superposición para juegos
Photo viewer and editor|Visionneuse et éditeur de photos|Visor y editor de fotos
Microsoft game collection|Collection de jeux Microsoft|Colección de juegos de Microsoft
Windows support app|Application d’assistance Windows|Aplicación de soporte de Windows
Collaboration platform|Plateforme de collaboration|Plataforma de colaboración
Classic Microsoft Paint app|Application Microsoft Paint classique|Aplicación clásica Microsoft Paint
Windows Camera app|Application Caméra de Windows|Aplicación Cámara de Windows
"""

TRANSLATIONS = {}
for _row in _ROWS.strip().splitlines():
    _key, _fr, _es = _row.split("|")
    TRANSLATIONS[_key] = {
        "fr": _fr.replace("\\n", "\n"),
        "es": _es.replace("\\n", "\n"),
    }
